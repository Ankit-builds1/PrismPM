"""LangGraph node functions for each stage of the PM analysis pipeline."""

from agents.feature_agent import group_feature_requests
from agents.prioritization_agent import calculate_priority, detect_analytics_conflicts
from agents.sentiment_agent import analyze_sentiment
from agents.theme_agent import extract_themes
from orchestration.state import CopilotState
from schemas.priority_schema import ScoringWeights


def sentiment_node(state: CopilotState) -> CopilotState:
    items = state.get("feedback_items", [])
    analyzed = []
    for item in items:
        res = analyze_sentiment(item.get("feedback_text", ""), rating=item.get("rating"))
        analyzed.append({**item, "sentiment": res["sentiment"], "sentiment_score": res["score"]})
    return {**state, "feedback_items": analyzed}


def theme_node(state: CopilotState) -> CopilotState:
    items = state.get("feedback_items", [])
    themes = extract_themes(items)
    return {**state, "themes": themes}


def feature_node(state: CopilotState) -> CopilotState:
    items = state.get("feedback_items", [])
    themes = state.get("themes", [])
    features = group_feature_requests(items, themes)
    return {**state, "features": features}


def prioritization_node(state: CopilotState) -> CopilotState:
    features = state.get("features", [])
    themes = state.get("themes", [])
    metrics = state.get("analytics_metrics", [])
    raw_weights = state.get("scoring_weights")
    weights = ScoringWeights(**raw_weights) if isinstance(raw_weights, dict) else ScoringWeights()

    priorities = calculate_priority(features, analytics_metrics=metrics, weights=weights)
    alerts = detect_analytics_conflicts(themes, metrics)
    return {
        **state,
        "priorities": priorities,
        "conflict_alerts": alerts,
        "human_review_required": True,
        "status": "awaiting_pm_review",
    }
