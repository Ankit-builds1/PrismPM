"""End-to-end FastAPI integration tests including workspace isolation."""

import os
from pathlib import Path
from fastapi.testclient import TestClient

# Use an isolated test database
os.environ["DATABASE_URL"] = "sqlite:///./test_prismpm.db"

from backend.main import app  # noqa: E402
from database.connection import Base, engine  # noqa: E402


def setup_module():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def teardown_module():
    engine.dispose()
    test_db = Path("test_prismpm.db")
    if test_db.exists():
        test_db.unlink()


def test_full_copilot_workflow_and_workspace_isolation():
    with TestClient(app) as client:
        # 1. Register User A
        r_a = client.post("/auth/register", json={"name": "Alice PM", "email": "alice@prismpm.dev", "password": "password123"})
        assert r_a.status_code == 201
        token_a = r_a.json()["access_token"]
        headers_a = {"Authorization": f"Bearer {token_a}"}

        ws_list = client.get("/workspaces", headers=headers_a).json()
        assert len(ws_list) == 1
        ws_a = ws_list[0]["workspace_id"]

        # 2. Register User B and verify Workspace Isolation (403 on User A's workspace)
        r_b = client.post("/auth/register", json={"name": "Bob PM", "email": "bob@prismpm.dev", "password": "password123"})
        assert r_b.status_code == 201
        headers_b = {"Authorization": f"Bearer {r_b.json()['access_token']}"}
        assert client.get(f"/workspaces/{ws_a}/feedback", headers=headers_b).status_code == 403

        # 3. Upload sample feedback & analytics to Workspace A
        sample_fb = Path(__file__).resolve().parent.parent / "data" / "sample_feedback.csv"
        sample_an = Path(__file__).resolve().parent.parent / "data" / "sample_analytics.csv"

        up_fb = client.post(
            f"/workspaces/{ws_a}/upload",
            headers=headers_a,
            files={"file": ("sample_feedback.csv", sample_fb.read_bytes(), "text/csv")},
        )
        assert up_fb.status_code == 200
        up_json = up_fb.json()
        assert up_json["ingested_count"] > 40
        assert up_json["pii_redacted_count"] >= 2
        assert up_json["duplicate_count"] >= 1

        up_an = client.post(
            f"/workspaces/{ws_a}/analytics/upload",
            headers=headers_a,
            files={"file": ("sample_analytics.csv", sample_an.read_bytes(), "text/csv")},
        )
        assert up_an.status_code == 200

        # 4. Run LangGraph Analysis
        an_res = client.post(f"/workspaces/{ws_a}/analyze", headers=headers_a)
        assert an_res.status_code == 200
        assert an_res.json()["themes_count"] >= 5
        assert an_res.json()["features_count"] >= 4

        # 5. Human-in-the-loop Priority Override
        priorities = client.get(f"/workspaces/{ws_a}/priorities", headers=headers_a).json()
        top_feat_id = priorities[0]["feature_id"]
        ov = client.patch(
            f"/workspaces/{ws_a}/priorities/{top_feat_id}",
            headers=headers_a,
            json={"pm_override_score": 95.0, "pm_approved": "approved", "pm_notes": "P0 for enterprise renewal"},
        )
        assert ov.status_code == 200
        assert ov.json()["pm_approved"] == "approved"

        # 6. Generate Grounded PRD & User Stories
        prd = client.post(
            f"/workspaces/{ws_a}/generate-prd",
            headers=headers_a,
            json={"feature_id": top_feat_id, "include_user_stories": True},
        )
        assert prd.status_code == 201
        assert len(prd.json()["evidence_citations"]) >= 1
        assert len(prd.json()["user_stories"]) >= 1

        # 7. Generate Roadmap
        rm = client.post(f"/workspaces/{ws_a}/roadmap/generate", headers=headers_a)
        assert rm.status_code == 200
        assert len(rm.json()) >= 1

        # 8. Conversational RAG Assistant
        chat = client.post(
            f"/workspaces/{ws_a}/chat",
            headers=headers_a,
            json={"question": "What are the biggest SSO login complaints?"},
        )
        assert chat.status_code == 200
        assert len(chat.json()["citations"]) >= 1
        assert chat.json()["structured_stats"]["total_feedback"] > 40

        # 9. Executive Summary
        summary = client.get(f"/workspaces/{ws_a}/executive-summary", headers=headers_a)
        assert summary.status_code == 200
        assert "PrismPM Executive Summary" in summary.json()["summary_markdown"]
