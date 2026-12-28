"""Feature Request Aggregation Agent."""

from typing import Dict, List

THEME_TO_FEATURE_MAP = {
    "Authentication & SSO": (
        "Reliable Enterprise SSO & Session Persistence",
        "Fix Google/SAML/Okta SSO redirect loops, 500 errors on iOS/Safari, and preserve unsaved work across session timeouts.",
    ),
    "Performance & Speed": (
        "Dashboard & Search Performance Optimization",
        "Reduce p95 dashboard load times, optimize search indexing, and fix bulk CSV import hangs/timeouts.",
    ),
    "Reporting & Export": (
        "Scheduled PDF, CSV & Executive Report Export",
        "Add reliable PDF, Excel, and large-CSV (>50MB) exports plus scheduled weekly executive report delivery.",
    ),
    "Integrations & Sync": (
        "Two-Way Jira, Linear & Slack Integration",
        "Enable direct export and two-way sync of approved roadmap items/user stories to Jira, Linear, GitHub, and Slack alerts.",
    ),
    "Billing & Pricing": (
        "Self-Serve Billing, Tax Accuracy & Invoice Portal",
        "Resolve double-charge/seat-upgrade bugs, fix tax calculation, and allow downloading past PDF invoices.",
    ),
    "Security & Permissions": (
        "Role-Based Access Control (RBAC) & Audit Logs",
        "Introduce Admin, Editor, and Read-Only Viewer roles per workspace with full audit trail logging.",
    ),
    "UI & Dark Mode": (
        "Dark Mode Theme & UI Polish",
        "Add optional Dark Mode theme, persistent search filters, and per-workspace notification preferences.",
    ),
}


def group_feature_requests(feedback_items: List[Dict], themes: List[Dict]) -> List[Dict]:
    """
    Aggregate actionable feature requests from extracted themes and feedback.
    Excludes pure praise themes and tracks both total mentions and unique customer counts.
    """
    features: List[Dict] = []
    for theme in themes:
        t_name = theme["theme_name"]
        if t_name == "Positive Experience & Support":
            continue
        if t_name in THEME_TO_FEATURE_MAP:
            title, desc = THEME_TO_FEATURE_MAP[t_name]
        else:
            title = f"Improve {t_name}"
            desc = theme.get("description") or f"Address customer requests related to {t_name}."

        features.append(
            {
                "title": title,
                "description": desc,
                "theme_name": t_name,
                "request_count": theme["mention_count"],
                "unique_customer_count": theme["unique_customer_count"],
                "negative_ratio": theme.get("negative_ratio", 0.0),
                "supporting_feedback_ids": theme["supporting_feedback_ids"],
            }
        )

    features.sort(key=lambda x: (x["unique_customer_count"], x["request_count"]), reverse=True)
    return features
