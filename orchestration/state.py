"""Shared state definition for the PrismPM LangGraph workflow."""

from typing import Dict, List, Optional, TypedDict


class CopilotState(TypedDict, total=False):
    workspace_id: str
    feedback_items: List[Dict]
    analytics_metrics: List[Dict]
    scoring_weights: Optional[Dict]
    themes: List[Dict]
    features: List[Dict]
    priorities: List[Dict]
    conflict_alerts: List[Dict]
    human_review_required: bool
    status: str
