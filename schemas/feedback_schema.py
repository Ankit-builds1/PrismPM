"""Feedback, support ticket, theme, and ingestion schemas."""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class FeedbackSchema(BaseModel):
    feedback_id: str
    workspace_id: str
    customer_id: Optional[str] = None
    feedback_text: str
    cleaned_text: Optional[str] = None
    source: str
    rating: Optional[int] = None
    sentiment: Optional[str] = None
    sentiment_score: Optional[float] = None
    theme_id: Optional[str] = None
    feature_id: Optional[str] = None
    pii_redacted: bool = False
    is_duplicate: bool = False
    created_at: datetime

    class Config:
        from_attributes = True


class FeedbackIn(BaseModel):
    customer_id: Optional[str] = None
    feedback_text: str = Field(..., min_length=1)
    source: str = "manual"
    rating: Optional[int] = Field(default=None, ge=1, le=5)
    created_at: Optional[datetime] = None


class SupportTicketSchema(BaseModel):
    ticket_id: str
    workspace_id: str
    customer_id: Optional[str] = None
    issue: str
    severity: str = "medium"
    status: str = "open"
    created_at: datetime

    class Config:
        from_attributes = True


class ThemeOut(BaseModel):
    theme_id: str
    workspace_id: str
    theme_name: str
    description: Optional[str] = None
    pain_point_summary: Optional[str] = None
    mention_count: int = 0
    unique_customer_count: int = 0
    negative_ratio: float = 0.0
    supporting_feedback_ids: List[str] = []
    created_at: datetime

    class Config:
        from_attributes = True


class IngestionSummary(BaseModel):
    workspace_id: str
    filename: str
    total_rows: int
    ingested_count: int
    duplicate_count: int
    invalid_count: int
    pii_redacted_count: int
    warnings: List[str] = []
