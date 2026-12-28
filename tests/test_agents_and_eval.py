"""Tests for AI agents, conflict detection, PRD grounding, and labeled evaluation set."""

import json
from pathlib import Path

from agents.feature_agent import group_feature_requests
from agents.prd_agent import generate_prd
from agents.prioritization_agent import calculate_priority, detect_analytics_conflicts
from agents.roadmap_agent import propose_roadmap
from agents.sentiment_agent import analyze_sentiment
from agents.theme_agent import classify_theme, extract_themes
from schemas.priority_schema import ScoringWeights


def test_labeled_evaluation_accuracy():
    eval_path = Path(__file__).resolve().parent.parent / "data" / "labeled_eval_set.json"
    dataset = json.loads(eval_path.read_text(encoding="utf-8"))

    sent_correct = 0
    theme_correct = 0
    for row in dataset:
        s_res = analyze_sentiment(row["feedback_text"])
        t_name, _ = classify_theme(row["feedback_text"])
        if s_res["sentiment"] == row["expected_sentiment"]:
            sent_correct += 1
        if t_name == row["expected_theme"]:
            theme_correct += 1

    assert sent_correct / len(dataset) >= 0.75
    assert theme_correct / len(dataset) >= 0.85


def test_vocal_customer_cap_and_conflict_detection():
    feedback = [
        {"feedback_id": "f1", "customer_id": "c1", "feedback_text": "SSO login fails with 500 error", "sentiment": "negative", "is_duplicate": False},
        {"feedback_id": "f2", "customer_id": "c2", "feedback_text": "Cannot sign in with corporate SSO", "sentiment": "negative", "is_duplicate": False},
        {"feedback_id": "f3", "customer_id": "c3", "feedback_text": "Okta SSO broken on mobile", "sentiment": "negative", "is_duplicate": False},
        {"feedback_id": "f4", "customer_id": "vocal_1", "feedback_text": "We need dark mode now!", "sentiment": "negative", "is_duplicate": False},
        {"feedback_id": "f5", "customer_id": "vocal_1", "feedback_text": "Why no dark mode yet?", "sentiment": "negative", "is_duplicate": False},
        {"feedback_id": "f6", "customer_id": "vocal_1", "feedback_text": "Still waiting for dark mode!", "sentiment": "negative", "is_duplicate": False},
    ]
    analytics = [
        {"metric_name": "sso_login_failure_rate", "metric_value": 18.4, "unit": "percent", "related_theme": "Authentication & SSO"},
        {"metric_name": "dark_mode_toggle_adoption", "metric_value": 2.1, "unit": "percent", "related_theme": "UI & Dark Mode"},
    ]

    themes = extract_themes(feedback)
    features = group_feature_requests(feedback, themes)
    priorities = calculate_priority(features, analytics_metrics=analytics, weights=ScoringWeights(vocal_customer_cap=True))

    assert priorities[0]["theme_name"] == "Authentication & SSO"
    alerts = detect_analytics_conflicts(themes, analytics)
    assert any(a["topic"] == "UI & Dark Mode" and a["severity"] in ("high", "medium") for a in alerts)


def test_prd_grounding_and_roadmap():
    feature = {"feature_id": "feat_1", "title": "Reliable Enterprise SSO", "description": "Fix SSO loops", "request_count": 3, "unique_customer_count": 3}
    evidence = [
        {"feedback_id": "fb_abc12345", "customer_id": "c1", "source": "app_store", "feedback_text": "Login with Google SSO fails with a 500 error."},
    ]
    prd = generate_prd(feature, evidence)
    assert "fb_abc12" in prd["problem_statement"]
    assert len(prd["requirements"]) >= 1
    assert len(prd["user_stories"]) >= 1

    roadmap = propose_roadmap(
        [{"feature_id": "feat_1", "feature_name": "Reliable Enterprise SSO", "priority_score": 82.0, "implementation_effort": 5.5, "pm_approved": "approved", "reasoning": "High impact"}]
    )
    assert roadmap[0]["quarter"] == "Q1 (Now)"
