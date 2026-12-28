"""Feature request and roadmap schemas."""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


class FeatureRequestOut(BaseModel):
    feature_id: str
    workspace_id: str
    title: str
    description: str
    request_count: int = 1
    unique_customer_count: int = 1
    theme_id: Optional[str] = None
    supporting_feedback_ids: List[str] = []
    status: str = "proposed"  # proposed, approved, rejected, planned
    created_at: datetime

    class Config:
        from_attributes = True


class RoadmapItemOut(BaseModel):
    roadmap_id: str
    workspace_id: str
    feature_id: str
    feature_title: str
    quarter: str  # e.g., Q1 (Now), Q2 (Next), Q3 (Later)
    priority_score: float
    effort_estimate: float
    status: str = "planned"
    rationale: str
    order_index: int = 0

    class Config:
        from_attributes = True


class RoadmapUpdateIn(BaseModel):
    quarter: Optional[str] = None
    status: Optional[str] = None
    order_index: Optional[int] = None
    rationale: Optional[str] = None
