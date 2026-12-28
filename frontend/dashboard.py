"""Main Streamlit dashboard views for PrismPM."""

import pandas as pd
import streamlit as st
from frontend.components import render_priority_matrix, render_sentiment_chart, render_themes_chart


def render_dashboard(api_call, workspace_id: str):
    """Render the multi-tab PrismPM Copilot workspace."""
    tab_ingest, tab_insights, tab_priority, tab_prd, tab_roadmap, tab_chat, tab_exec = st.tabs(
        [
            "1. Ingest Data",
            "2. Themes & Evidence",
            "3. Prioritization (HITL)",
            "4. PRDs & Stories",
            "5. Roadmap",
            "6. AI Copilot Chat",
            "7. Executive Summary",
        ]
    )

    # --- TAB 1: INGEST ---
    with tab_ingest:
        st.subheader("Upload Customer Feedback & Product Analytics")
        col1, col2 = st.columns(2)
        with col1:
            fb_file = st.file_uploader("Feedback File (CSV, XLSX, PDF, DOCX, JSON, TXT)", type=["csv", "xlsx", "pdf", "docx", "json", "txt"])
            if fb_file and st.button("Ingest Feedback File"):
                res = api_call("POST", f"/workspaces/{workspace_id}/upload", files={"file": (fb_file.name, fb_file.getvalue())})
                if res:
                    st.success(
                        f"Ingested {res['ingested_count']} new records "
                        f"(Duplicates skipped: {res['duplicate_count']}, Invalid: {res['invalid_count']}, PII redacted: {res['pii_redacted_count']})."
                    )
                    if res.get("warnings"):
                        with st.expander("Ingestion Warnings"):
                            for w in res["warnings"]:
                                st.write(f"- {w}")

        with col2:
            an_file = st.file_uploader("Product Analytics File (CSV, XLSX, JSON)", type=["csv", "xlsx", "json"])
            if an_file and st.button("Ingest Analytics Metrics"):
                res = api_call("POST", f"/workspaces/{workspace_id}/analytics/upload", files={"file": (an_file.name, an_file.getvalue())})
                if res is not None:
                    st.success(f"Uploaded {len(res)} analytics metrics.")

        st.markdown("---")
        st.subheader("Run LangGraph AI Analysis Pipeline")
        c_w1, c_w2, c_w3, c_w4 = st.columns(4)
        w_impact = c_w1.slider("Impact Weight", 0.0, 1.0, 0.45, 0.05)
        w_value = c_w2.slider("Business Value Weight", 0.0, 1.0, 0.35, 0.05)
        w_effort = c_w3.slider("Effort Penalty Weight", 0.0, 1.0, 0.20, 0.05)
        cap_vocal = c_w4.checkbox("Cap Vocal Customer Bias", value=True)

        if st.button("Run PrismPM Analysis & Prioritization"):
            payload = {
                "framework": "RICE_WEIGHTED",
                "impact_weight": w_impact,
                "business_value_weight": w_value,
                "effort_penalty_weight": w_effort,
                "vocal_customer_cap": cap_vocal,
            }
            res = api_call("POST", f"/workspaces/{workspace_id}/analyze", json=payload)
            if res:
                st.success(f"Analysis complete: {res['themes_count']} themes, {res['features_count']} feature opportunities. Status: {res['status']}")

    # --- TAB 2: THEMES & EVIDENCE ---
    with tab_insights:
        st.subheader("Customer Themes, Sentiment & Evidence Traceability")
        feedback_list = api_call("GET", f"/workspaces/{workspace_id}/feedback") or []
        themes = api_call("GET", f"/workspaces/{workspace_id}/themes") or []
        conflicts = api_call("GET", f"/workspaces/{workspace_id}/conflicts") or []

        sent_counts = {
            "negative": sum(1 for f in feedback_list if f.get("sentiment") == "negative"),
            "neutral": sum(1 for f in feedback_list if f.get("sentiment") == "neutral"),
            "positive": sum(1 for f in feedback_list if f.get("sentiment") == "positive"),
        }

        c1, c2 = st.columns(2)
        with c1:
            render_sentiment_chart(sent_counts)
        with c2:
            render_themes_chart(themes)

        if conflicts:
            st.markdown("### Feedback vs. Analytics Conflict Alerts")
            for alert in conflicts:
                sev = alert["severity"].upper()
                msg = f"**[{sev}] {alert['topic']}** — Feedback: {alert['feedback_signal']} | Analytics: {alert['analytics_signal']} | *Recommendation:* {alert['recommendation']}"
                if sev == "HIGH":
                    st.error(msg)
                elif sev == "MEDIUM":
                    st.warning(msg)
                else:
                    st.info(msg)

        st.markdown("### Inspect Supporting Evidence Behind Each Theme")
        if themes:
            selected_theme_name = st.selectbox("Select Theme to Inspect", [t["theme_name"] for t in themes])
            selected_theme = next((t for t in themes if t["theme_name"] == selected_theme_name), None)
            if selected_theme:
                st.write(f"**Description:** {selected_theme.get('description')}")
                st.write(f"**Unique Customers:** {selected_theme['unique_customer_count']} | **Total Mentions:** {selected_theme['mention_count']} | **Negative Ratio:** {int(selected_theme['negative_ratio']*100)}%")
                ev_ids = set(selected_theme.get("supporting_feedback_ids") or [])
                ev_rows = [f for f in feedback_list if f["feedback_id"] in ev_ids]
                if ev_rows:
                    df_ev = pd.DataFrame(ev_rows)[["feedback_id", "customer_id", "source", "sentiment", "rating", "feedback_text"]]
                    st.dataframe(df_ev)

    # --- TAB 3: PRIORITIZATION (HUMAN IN THE LOOP) ---
    with tab_priority:
        st.subheader("Feature Prioritization & Human-in-the-Loop Review")
        priorities = api_call("GET", f"/workspaces/{workspace_id}/priorities") or []
        if not priorities:
            st.info("No prioritized features yet. Upload feedback and click 'Run PrismPM Analysis & Prioritization' in Tab 1.")
        else:
            render_priority_matrix(priorities)
            df_p = pd.DataFrame(priorities)[
                ["feature_name", "unique_customer_count", "request_count", "customer_impact", "business_value", "implementation_effort", "priority_score", "pm_override_score", "pm_approved", "reasoning"]
            ]
            st.dataframe(df_p)

            st.markdown("### PM Override & Approval Checkpoint")
            chosen_name = st.selectbox("Choose Feature to Review", [p["feature_name"] for p in priorities])
            chosen = next(p for p in priorities if p["feature_name"] == chosen_name)
            with st.form("hitl_override_form"):
                col_a, col_b, col_c = st.columns(3)
                new_score = col_a.number_input("PM Override Score (0-100)", min_value=0.0, max_value=100.0, value=float(chosen.get("pm_override_score") or chosen["priority_score"]))
                approval = col_b.selectbox("PM Decision", ["pending", "approved", "rejected"], index=["pending", "approved", "rejected"].index(chosen.get("pm_approved", "pending")))
                notes = col_c.text_input("PM Rationale / Notes", value=chosen.get("pm_notes") or "")
                if st.form_submit_button("Save PM Decision"):
                    updated = api_call(
                        "PATCH",
                        f"/workspaces/{workspace_id}/priorities/{chosen['feature_id']}",
                        json={"pm_override_score": new_score, "pm_approved": approval, "pm_notes": notes},
                    )
                    if updated:
                        st.success(f"Updated '{chosen_name}' -> Decision: {approval}, Score: {new_score}")

    # --- TAB 4: PRDs & USER STORIES ---
    with tab_prd:
        st.subheader("Evidence-Grounded PRDs & User Stories")
        features = api_call("GET", f"/workspaces/{workspace_id}/features") or []
        if features:
            col_f, col_aud = st.columns([2, 1])
            feat_title = col_f.selectbox("Select Feature for PRD", [f["title"] for f in features])
            audience = col_aud.text_input("Target Audience", value="Enterprise & Self-Serve Users")
            chosen_feat = next(f for f in features if f["title"] == feat_title)
            if st.button("Generate Grounded PRD & User Stories"):
                prd = api_call(
                    "POST",
                    f"/workspaces/{workspace_id}/generate-prd",
                    json={"feature_id": chosen_feat["feature_id"], "target_audience": audience, "include_user_stories": True},
                )
                if prd:
                    st.success(f"Generated {prd['title']}")

        prds = api_call("GET", f"/workspaces/{workspace_id}/prds") or []
        for prd in prds:
            with st.expander(f"{prd['title']} ({prd['created_at'][:10]})", expanded=True):
                st.markdown(f"**Problem Statement:** {prd['problem_statement']}")
                st.markdown("**Goals:**")
                for g in prd.get("goals", []):
                    st.write(f"- {g}")
                st.markdown("**Requirements (with Evidence):**")
                for r in prd.get("requirements", []):
                    st.write(f"- {r}")
                st.markdown("**Success Metrics:**")
                for m in prd.get("success_metrics", []):
                    st.write(f"- {m}")
                st.markdown("**Customer Evidence Citations:**")
                for c in prd.get("evidence_citations", []):
                    st.code(c)
                if prd.get("user_stories"):
                    st.markdown("**User Stories & Acceptance Criteria:**")
                    for us in prd["user_stories"]:
                        st.write(f"- **[{us['priority'].upper()}] ({us['persona']})** {us['user_story']}")
                        for ac in us.get("acceptance_criteria", []):
                            st.write(f"  - AC: {ac}")

    # --- TAB 5: ROADMAP ---
    with tab_roadmap:
        st.subheader("Product Roadmap Planning")
        if st.button("Generate / Refresh Proposed Roadmap"):
            res = api_call("POST", f"/workspaces/{workspace_id}/roadmap/generate")
            if res is not None:
                st.success(f"Generated roadmap with {len(res)} items.")

        roadmap = api_call("GET", f"/workspaces/{workspace_id}/roadmap") or []
        if roadmap:
            q_cols = st.columns(3)
            quarters = ["Q1 (Now)", "Q2 (Next)", "Q3 (Later)"]
            for idx, q_name in enumerate(quarters):
                with q_cols[idx]:
                    st.markdown(f"### {q_name}")
                    for item in [r for r in roadmap if r["quarter"] == q_name]:
                        st.info(f"**{item['feature_title']}**\n\nScore: `{item['priority_score']}` | Effort: `{item['effort_estimate']}` | Status: `{item['status']}`")

            st.markdown("### Edit Roadmap Item")
            rm_title = st.selectbox("Select Roadmap Item", [r["feature_title"] for r in roadmap])
            rm_item = next(r for r in roadmap if r["feature_title"] == rm_title)
            c1, c2 = st.columns(2)
            new_q = c1.selectbox("Move to Quarter", quarters, index=quarters.index(rm_item["quarter"]) if rm_item["quarter"] in quarters else 0)
            new_st = c2.selectbox("Status", ["planned", "approved", "in_progress", "shipped"])
            if st.button("Update Roadmap Item"):
                api_call("PATCH", f"/workspaces/{workspace_id}/roadmap/{rm_item['roadmap_id']}", json={"quarter": new_q, "status": new_st})
                st.success("Roadmap updated.")

    # --- TAB 6: CONVERSATIONAL ASSISTANT ---
    with tab_chat:
        st.subheader("Ask PrismPM (RAG + Structured Intelligence)")
        question = st.text_input("Ask a question about your customers, pain points, or priorities:", placeholder="What are enterprise users complaining about most?")
        if st.button("Ask Copilot") and question.strip():
            ans = api_call("POST", f"/workspaces/{workspace_id}/chat", json={"question": question.strip(), "top_k": 6})
            if ans:
                st.markdown(ans["answer"])
                if ans.get("citations"):
                    with st.expander("View Retrieved Evidence Citations"):
                        for c in ans["citations"]:
                            st.write(f"- `[{c['feedback_id'][:8]}]` (score={c['relevance_score']}, source={c['source']}, customer={c['customer_id']}): {c['excerpt']}")

    # --- TAB 7: EXECUTIVE SUMMARY ---
    with tab_exec:
        st.subheader("Executive Summary & Reporting")
        summary = api_call("GET", f"/workspaces/{workspace_id}/executive-summary")
        if summary:
            m1, m2, m3 = st.columns(3)
            m1.metric("Total Feedback", summary["total_feedback"])
            m2.metric("Unique Customers", summary["unique_customers"])
            m3.metric("Negative Feedback", summary["sentiment_breakdown"].get("negative", 0))
            st.markdown(summary["summary_markdown"])
            st.download_button(
                "Download Executive Summary (Markdown)",
                data=summary["summary_markdown"],
                file_name="prismpm_executive_summary.md",
                mime="text/markdown",
            )
