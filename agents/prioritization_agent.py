"""AI-Based Prioritization, Impact Analysis, and Feedback-vs-Analytics Conflict Detection."""

from typing import Dict, List, Optional
from schemas.priority_schema import ScoringWeights

EFFORT_ESTIMATES = {
    "Authentication & SSO": 5.5,
    "Performance & Speed": 6.5,
    "Reporting & Export": 4.0,
    "Integrations & Sync": 7.0,
    "Billing & Pricing": 4.5,
    "Security & Permissions": 6.0,
    "UI & Dark Mode": 2.5,
}


def detect_analytics_conflicts(themes: List[Dict], analytics_metrics: List[Dict]) -> List[Dict]:
    """
    Compare qualitative customer feedback against quantitative product analytics
    to surface conflicts (e.g., vocal requests with low actual feature adoption, or
    high failure rates confirming customer pain).
    """
    alerts: List[Dict] = []
    metrics_by_theme: Dict[str, List[Dict]] = {}
    for m in analytics_metrics:
        rt = (m.get("related_theme") or "").strip()
        if rt:
            metrics_by_theme.setdefault(rt, []).append(m)

    for theme in themes:
        t_name = theme["theme_name"]
        linked = metrics_by_theme.get(t_name, [])
        mentions = theme.get("mention_count", 0)
        unique_cust = theme.get("unique_customer_count", 0)

        # Detect vocal-customer distortion (many mentions from very few customers)
        if mentions >= 3 and unique_cust > 0 and (mentions / unique_cust) >= 1.5:
            alerts.append(
                {
                    "topic": t_name,
                    "feedback_signal": f"{mentions} mentions came from only {unique_cust} unique customer(s).",
                    "analytics_signal": "High mention-to-customer ratio indicates a vocal minority.",
                    "severity": "medium",
                    "recommendation": "Use unique_customer_count rather than raw mention count when prioritizing.",
                }
            )

        for m in linked:
            m_name = m["metric_name"].lower()
            val = float(m["metric_value"])
            if "adoption" in m_name and val < 10.0 and mentions >= 3:
                alerts.append(
                    {
                        "topic": t_name,
                        "feedback_signal": f"Customers submitted {mentions} requests mentioning {t_name}.",
                        "analytics_signal": f"{m['metric_name']} is only {val}{m.get('unit') or '%'} in telemetry.",
                        "severity": "high",
                        "recommendation": f"Feedback and behavior conflict: {t_name} is loudly requested but shows low actual adoption ({val}%). Validate demand before committing sprint capacity.",
                    }
                )
            elif ("failure" in m_name or "load_time" in m_name or "failed" in m_name) and val > 10:
                alerts.append(
                    {
                        "topic": t_name,
                        "feedback_signal": f"{unique_cust} unique customers reported pain in {t_name}.",
                        "analytics_signal": f"Confirmed by telemetry: {m['metric_name']} = {val} ({m.get('unit') or ''}).",
                        "severity": "info",
                        "recommendation": f"Strong alignment: analytics confirms {t_name} is a real, high-severity bottleneck.",
                    }
                )
    return alerts


def calculate_priority(
    features: List[Dict],
    analytics_metrics: Optional[List[Dict]] = None,
    weights: Optional[ScoringWeights] = None,
) -> List[Dict]:
    """
    Rank features using configurable weights and produce inspectable reasoning.
    When vocal_customer_cap is True, scoring uses unique_customer_count instead of raw mentions.
    """
    weights = weights or ScoringWeights()
    analytics_metrics = analytics_metrics or []

    metrics_by_theme: Dict[str, List[Dict]] = {}
    for m in analytics_metrics:
        rt = (m.get("related_theme") or "").strip()
        if rt:
            metrics_by_theme.setdefault(rt, []).append(m)

    max_cust = max((f["unique_customer_count"] for f in features), default=1) or 1
    scored: List[Dict] = []

    for feat in features:
        t_name = feat.get("theme_name", "")
        demand_count = feat["unique_customer_count"] if weights.vocal_customer_cap else feat["request_count"]
        neg_ratio = feat.get("negative_ratio", 0.3)

        # Customer impact (1-10): driven by unique customer reach + negative severity
        customer_impact = round(min(10.0, 2.5 + 5.5 * (demand_count / max_cust) + 2.0 * neg_ratio), 2)

        # Business value (1-10): boosted if telemetry confirms revenue/enterprise/reliability impact
        business_value = 5.5 + (2.5 * (demand_count / max_cust))
        telemetry_notes = []
        for m in metrics_by_theme.get(t_name, []):
            m_name = m["metric_name"].lower()
            val = float(m["metric_value"])
            if "failure" in m_name or "failed" in m_name or "load_time" in m_name:
                business_value += 1.5
                telemetry_notes.append(f"confirmed by {m['metric_name']}={val}")
            elif "adoption" in m_name and val < 10.0:
                business_value -= 2.0
                telemetry_notes.append(f"tempered by low {m['metric_name']}={val}%")
        business_value = round(max(1.0, min(10.0, business_value)), 2)

        effort = EFFORT_ESTIMATES.get(t_name, 5.0)

        # Normalize weighted score to 0-100 scale
        raw_score = (
            weights.impact_weight * customer_impact
            + weights.business_value_weight * business_value
            + weights.effort_penalty_weight * (11.0 - effort)
        ) * 10.0
        priority_score = round(max(0.0, min(100.0, raw_score)), 2)

        reasoning_parts = [
            f"Reached {feat['unique_customer_count']} unique customers ({feat['request_count']} total mentions, {int(neg_ratio * 100)}% negative).",
            f"Impact={customer_impact}/10, Business Value={business_value}/10, Effort={effort}/10.",
        ]
        if weights.vocal_customer_cap and feat["request_count"] > feat["unique_customer_count"]:
            reasoning_parts.append("Vocal-customer cap applied (scored on unique customers, not duplicate/repeated asks).")
        if telemetry_notes:
            reasoning_parts.append("Analytics signal: " + "; ".join(telemetry_notes) + ".")

        scored.append(
            {
                **feat,
                "customer_impact": customer_impact,
                "business_value": business_value,
                "implementation_effort": effort,
                "priority_score": priority_score,
                "reasoning": " ".join(reasoning_parts),
            }
        )

    scored.sort(key=lambda x: x["priority_score"], reverse=True)
    return scored
