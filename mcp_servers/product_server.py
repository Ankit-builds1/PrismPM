"""
PrismPM MCP Server (Model Context Protocol).

Exposes workspace-scoped product intelligence tools:
- search_feedback(workspace_id, query, top_k)
- get_product_metrics(workspace_id)
- get_prioritized_features(workspace_id)
- save_prd(workspace_id, feature_id, target_audience)

Requires Python 3.10+ and `mcp` package to run as a standalone MCP server.
All underlying tool functions can also be imported directly in Python 3.9+.
"""

from typing import Dict, List
from database import crud
from database.connection import SessionLocal, init_db
from rag.retrieval import retrieve_context
from agents.prd_agent import generate_prd


def search_feedback(workspace_id: str, query: str, top_k: int = 5) -> List[Dict]:
    """Search customer feedback in a workspace using RAG semantic retrieval."""
    return retrieve_context(workspace_id=workspace_id, query=query, top_k=top_k)


def get_product_metrics(workspace_id: str) -> List[Dict]:
    """Retrieve stored product analytics metrics for a workspace."""
    init_db()
    db = SessionLocal()
    try:
        rows = crud.get_analytics_metrics(db, workspace_id)
        return [
            {
                "metric_name": m.metric_name,
                "metric_value": m.metric_value,
                "unit": m.unit,
                "related_theme": m.related_theme,
            }
            for m in rows
        ]
    finally:
        db.close()


def get_prioritized_features(workspace_id: str) -> List[Dict]:
    """Return ranked feature opportunities for a workspace."""
    init_db()
    db = SessionLocal()
    try:
        rows = crud.get_priorities(db, workspace_id)
        return [
            {
                "feature_id": p.feature_id,
                "feature_name": p.feature_name,
                "priority_score": p.pm_override_score if p.pm_override_score is not None else p.priority_score,
                "pm_approved": p.pm_approved,
                "reasoning": p.reasoning,
            }
            for p in rows
        ]
    finally:
        db.close()


def save_prd(workspace_id: str, feature_id: str, target_audience: str = "End users") -> Dict:
    """Generate an evidence-grounded PRD for a feature."""
    init_db()
    db = SessionLocal()
    try:
        from database import models
        feat = (
            db.query(models.FeatureRequest)
            .filter(models.FeatureRequest.workspace_id == workspace_id, models.FeatureRequest.feature_id == feature_id)
            .first()
        )
        if not feat:
            return {"error": f"Feature {feature_id} not found in workspace {workspace_id}"}
        evidence = crud.get_feedback_by_ids(db, workspace_id, feat.supporting_feedback_ids or [])
        ev_dicts = [
            {"feedback_id": f.feedback_id, "customer_id": f.customer_id, "source": f.source, "feedback_text": f.feedback_text}
            for f in evidence
        ]
        return generate_prd(
            {"title": feat.title, "description": feat.description, "request_count": feat.request_count, "unique_customer_count": feat.unique_customer_count},
            ev_dicts,
            target_audience=target_audience,
        )
    finally:
        db.close()


if __name__ == "__main__":
    try:
        from mcp.server.fastmcp import FastMCP

        mcp = FastMCP("PrismPM")
        mcp.tool()(search_feedback)
        mcp.tool()(get_product_metrics)
        mcp.tool()(get_prioritized_features)
        mcp.tool()(save_prd)
        mcp.run()
    except ImportError:
        print("MCP Python SDK ('mcp') requires Python 3.10+. Tool functions are ready for direct import.")
