"""Roadmap Planning Agent."""

from typing import Dict, List


def propose_roadmap(priorities: List[Dict]) -> List[Dict]:
    """
    Sequence prioritized features into Q1 (Now), Q2 (Next), and Q3 (Later)
    based on effective priority score (PM override if set) and effort estimate.
    """
    items = []
    sorted_p = sorted(
        priorities,
        key=lambda x: x.get("pm_override_score") if x.get("pm_override_score") is not None else x["priority_score"],
        reverse=True,
    )

    q1_effort = 0.0
    q2_effort = 0.0

    for idx, p in enumerate(sorted_p):
        if p.get("pm_approved") == "rejected":
            continue
        eff = float(p.get("implementation_effort", 5.0))
        score = float(p.get("pm_override_score") if p.get("pm_override_score") is not None else p["priority_score"])

        if q1_effort + eff <= 14.0 and score >= 60.0:
            quarter = "Q1 (Now)"
            q1_effort += eff
        elif q2_effort + eff <= 16.0:
            quarter = "Q2 (Next)"
            q2_effort += eff
        else:
            quarter = "Q3 (Later)"

        items.append(
            {
                "feature_id": p["feature_id"],
                "feature_title": p["feature_name"],
                "quarter": quarter,
                "priority_score": score,
                "effort_estimate": eff,
                "status": "approved" if p.get("pm_approved") == "approved" else "planned",
                "rationale": f"Sequenced in {quarter} (Score={score}, Effort={eff}/10). {p.get('reasoning', '')[:140]}",
                "order_index": idx,
            }
        )

    return items
