"""Theme Extraction Agent with evidence traceability."""

from collections import defaultdict
from typing import Dict, List, Tuple

THEME_RULES: List[Tuple[str, str, List[str]]] = [
    (
        "Authentication & SSO",
        "Login failures, SSO/SAML/Okta redirect loops, 2FA delays, and session timeouts.",
        ["sso", "saml", "okta", "login", "sign in", "authentication", "two-factor", "2fa", "password", "locked out", "session"],
    ),
    (
        "Performance & Speed",
        "Slow dashboard loading, search latency, chart lag, and bulk import timeouts.",
        ["slow", "latency", "seconds", "timeout", "hangs", "freezes", "lag", "performance", "loading", "crash", "crashes"],
    ),
    (
        "Reporting & Export",
        "Missing PDF, CSV, Excel, and PowerPoint exports or large-file export failures.",
        ["export", "pdf", "csv", "excel", "powerpoint", "scheduled", "report", "reports", "50mb"],
    ),
    (
        "Integrations & Sync",
        "Requested integrations with Jira, Linear, GitHub, Slack, and webhook/API limits.",
        ["jira", "linear", "github", "slack", "integration", "sync", "webhook", "api", "zendesk"],
    ),
    (
        "Billing & Pricing",
        "Double charges, tax calculation errors, invoice downloads, and seat-upgrade billing issues.",
        ["billing", "invoice", "invoices", "tax", "credit card", "charged", "refund", "pricing", "subscription", "seats"],
    ),
    (
        "Security & Permissions",
        "Role-based access control (RBAC), workspace permissions, and audit logging.",
        ["rbac", "role-based", "permissions", "interns", "security", "audit", "read-only", "access control"],
    ),
    (
        "UI & Dark Mode",
        "Dark mode theme requests and minor UI/UX polish such as filter persistence or notifications.",
        ["dark mode", "theme", "offline", "notifications", "filters", "ui"],
    ),
    (
        "Positive Experience & Support",
        "Praise for customer support responsiveness, intuitive UI, onboarding, and PM workflows.",
        ["amazing", "best", "love", "intuitive", "onboarding", "solved", "saved", "great", "helpful"],
    ),
]


def classify_theme(text: str) -> Tuple[str, str]:
    """Match a feedback text to the strongest theme rule."""
    lower = (text or "").lower()
    best_name = "General Product Feedback"
    best_desc = "Miscellaneous product suggestions and usability feedback."
    best_hits = 0

    for name, desc, keywords in THEME_RULES:
        hits = sum(1 for kw in keywords if kw in lower)
        if hits > best_hits:
            best_hits = hits
            best_name = name
            best_desc = desc

    return best_name, best_desc


def extract_themes(feedback_items: List[Dict]) -> List[Dict]:
    """
    Group feedback items into recurring themes while preserving supporting feedback_ids
    and distinguishing total mentions from unique customers.
    """
    grouped: Dict[str, Dict] = {}

    for item in feedback_items:
        if item.get("is_duplicate"):
            continue
        text = item.get("feedback_text", "")
        theme_name, desc = classify_theme(text)
        bucket = grouped.setdefault(
            theme_name,
            {
                "theme_name": theme_name,
                "description": desc,
                "items": [],
                "customers": set(),
                "neg_count": 0,
                "supporting_feedback_ids": [],
            },
        )
        bucket["items"].append(item)
        if item.get("customer_id"):
            bucket["customers"].add(item["customer_id"])
        else:
            bucket["customers"].add(f"anon:{item['feedback_id']}")
        if item.get("sentiment") == "negative":
            bucket["neg_count"] += 1
        bucket["supporting_feedback_ids"].append(item["feedback_id"])

    results: List[Dict] = []
    for name, data in grouped.items():
        total = len(data["items"])
        unique_cust = len(data["customers"])
        neg_ratio = round(data["neg_count"] / total, 3) if total else 0.0
        sample_quotes = [it["feedback_text"][:110] for it in data["items"][:2]]
        pain_summary = f"{total} mentions from {unique_cust} unique customers ({int(neg_ratio * 100)}% negative). Sample: " + " | ".join(sample_quotes)
        results.append(
            {
                "theme_name": name,
                "description": data["description"],
                "pain_point_summary": pain_summary,
                "mention_count": total,
                "unique_customer_count": unique_cust,
                "negative_ratio": neg_ratio,
                "supporting_feedback_ids": data["supporting_feedback_ids"],
            }
        )

    results.sort(key=lambda x: (x["unique_customer_count"], x["mention_count"]), reverse=True)
    return results
