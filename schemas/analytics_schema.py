"""Product analytics and conflict-detection schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class AnalyticsMetricIn(BaseModel):
    metric_name: str
    metric_value: float
    unit: Optional[str] = None
    segment: Optional[str] = None
    period: Optional[str] = None
    related_theme: Optional[str] = None


class AnalyticsMetricOut(BaseModel):
    metric_id: str
    workspace_id: str
    metric_name: str
    metric_value: float
    unit: Optional[str] = None
    segment: Optional[str] = None
    period: Optional[str] = None
    related_theme: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ConflictAlert(BaseModel):
    topic: str
    feedback_signal: str
    analytics_signal: str
    severity: str
    recommendation: str
