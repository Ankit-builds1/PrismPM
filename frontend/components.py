"""Reusable SaaS UI cards and interactive Plotly charts for PRISM PM."""

from typing import Dict, List, Optional
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from frontend.styles import escape_html, lucide_icon, render_html


def _to_plain_plotly(fig):
    """Convert numpy arrays in Plotly traces to plain Python lists for Streamlit 1.12 compatibility."""
    for trace in fig.data:
        for attr in ("x", "y", "values", "labels", "text", "hovertext", "customdata"):
            val = getattr(trace, attr, None)
            if val is not None and hasattr(val, "tolist"):
                setattr(trace, attr, val.tolist())
        marker = getattr(trace, "marker", None)
        if marker is not None:
            for mattr in ("size", "color"):
                mval = getattr(marker, mattr, None)
                if mval is not None and hasattr(mval, "tolist"):
                    setattr(marker, mattr, mval.tolist())
    return fig


def render_page_header(
    title: str,
    subtitle: str,
    workspace_name: str,
    user: Dict,
    last_analysis_ts: Optional[str] = None,
    conflict_count: int = 0,
):
    """Render a polished SaaS page header with workspace info, timestamp, bell & avatar."""
    initials = "".join(p[0].upper() for p in (user.get("name") or "PM").split()[:2]) or "PM"
    ts_badge = f"Last analysis: {escape_html(last_analysis_ts)}" if last_analysis_ts else "Analysis: Ready"
    bell_color = "#EF4444" if conflict_count > 0 else "#64748B"
    bell_badge = (
        f'<span class="prism-badge prism-badge-red">{conflict_count} Alerts</span>'
        if conflict_count > 0
        else '<span class="prism-badge prism-badge-slate">0 Alerts</span>'
    )

    render_html(
        f"""
        <div class="prism-header-bar">
            <div>
                <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
                    <h2 style="margin:0;font-size:1.55rem;font-weight:700;color:#0F172A;letter-spacing:-0.02em;">{escape_html(title)}</h2>
                    <span class="prism-badge">{escape_html(workspace_name)}</span>
                </div>
                <p style="margin:4px 0 0 0;font-size:0.9rem;color:#64748B;">{escape_html(subtitle)}</p>
            </div>
            <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
                <span class="prism-badge prism-badge-slate">{ts_badge}</span>
                <span style="display:inline-flex;align-items:center;gap:5px;">{lucide_icon("bell", bell_color, 17)} {bell_badge}</span>
                <div class="prism-avatar" title="{escape_html(user.get('email', ''))}">{escape_html(initials)}</div>
            </div>
        </div>
        """
    )


def render_workflow_card(step_num: int, title: str, description: str, stat_text: str, progress_pct: int, icon_name: str):
    """Render one of the 4 horizontal workflow progress cards."""
    pct = max(0, min(100, int(progress_pct)))
    badge_cls = "prism-badge-green" if pct >= 100 else ("prism-badge" if pct > 0 else "prism-badge-slate")
    status_label = "Completed" if pct >= 100 else ("In Progress" if pct > 0 else "Pending")
    render_html(
        f"""
        <div class="prism-card" style="height:100%;">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.55rem;">
                <div style="display:flex;align-items:center;gap:8px;">
                    <div style="width:32px;height:32px;border-radius:9px;background:#EEF2FF;display:flex;align-items:center;justify-content:center;">
                        {lucide_icon(icon_name, "#4F46E5", 17)}
                    </div>
                    <span style="font-size:0.74rem;font-weight:700;color:#64748B;text-transform:uppercase;letter-spacing:0.04em;">Step {step_num}</span>
                </div>
                <span class="prism-badge {badge_cls}">{status_label}</span>
            </div>
            <div style="font-size:1rem;font-weight:700;color:#0F172A;margin-bottom:0.2rem;">{escape_html(title)}</div>
            <div style="font-size:0.82rem;color:#64748B;line-height:1.4;min-height:36px;">{escape_html(description)}</div>
            <div style="font-size:0.8rem;font-weight:600;color:#334155;margin-top:0.55rem;">{escape_html(stat_text)}</div>
            <div class="prism-progress-track">
                <div class="prism-progress-fill" style="width:{pct}%;"></div>
            </div>
        </div>
        """
    )


def render_kpi_card(label: str, value: str, subtext: str, icon_name: str, accent_hex: str = "#4F46E5", bg_hex: str = "#EEF2FF"):
    """Render a modern SaaS KPI statistics card."""
    render_html(
        f"""
        <div class="prism-card">
            <div style="display:flex;justify-content:space-between;align-items:flex-start;">
                <div>
                    <div style="font-size:0.8rem;font-weight:600;color:#64748B;text-transform:uppercase;letter-spacing:0.04em;">{escape_html(label)}</div>
                    <div style="font-size:1.85rem;font-weight:800;color:#0F172A;margin:0.25rem 0 0.15rem 0;letter-spacing:-0.02em;">{escape_html(value)}</div>
                    <div style="font-size:0.8rem;color:{accent_hex};font-weight:600;">{escape_html(subtext)}</div>
                </div>
                <div style="width:40px;height:40px;border-radius:11px;background:{bg_hex};display:flex;align-items:center;justify-content:center;">
                    {lucide_icon(icon_name, accent_hex, 20)}
                </div>
            </div>
        </div>
        """
    )


def render_sentiment_stacked_bar(feedback_list: List[Dict], title: str = "Weekly Customer Sentiment Trends"):
    """Interactive stacked bar chart of Positive / Negative / Neutral feedback grouped by week."""
    if not feedback_list:
        st.info("Upload feedback and run analysis to view weekly sentiment trends.")
        return

    df = pd.DataFrame(feedback_list)
    if "created_at" not in df.columns or df["created_at"].isna().all():
        st.info("No timestamp data available for weekly trend grouping.")
        return

    df["dt"] = pd.to_datetime(df["created_at"], errors="coerce")
    df = df.dropna(subset=["dt"])
    if df.empty:
        st.info("No valid timestamps found for weekly trend chart.")
        return

    df["sentiment"] = df["sentiment"].fillna("neutral").str.capitalize()
    df["week"] = df["dt"].dt.to_period("W").apply(lambda p: p.start_time.strftime("%Y-%m-%d"))

    grouped = df.groupby(["week", "sentiment"]).size().reset_index(name="count")
    fig = px.bar(
        grouped,
        x="week",
        y="count",
        color="sentiment",
        barmode="stack",
        color_discrete_map={"Positive": "#10B981", "Negative": "#EF4444", "Neutral": "#94A3B8"},
        labels={"week": "Week Starting", "count": "Feedback Count", "sentiment": "Sentiment"},
        title=title,
    )
    fig.update_layout(
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        margin=dict(t=42, b=16, l=12, r=12),
        height=330,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    st.plotly_chart(_to_plain_plotly(fig), use_container_width=True)


def render_sentiment_chart(sentiment_counts: Dict[str, int]):
    labels = ["Negative", "Neutral", "Positive"]
    values = [
        sentiment_counts.get("negative", 0),
        sentiment_counts.get("neutral", 0),
        sentiment_counts.get("positive", 0),
    ]
    if sum(values) == 0:
        st.info("Run analysis to view sentiment distribution.")
        return
    fig = px.pie(
        names=labels,
        values=values,
        color=labels,
        color_discrete_map={"Negative": "#EF4444", "Neutral": "#94A3B8", "Positive": "#10B981"},
        title="Customer Sentiment Distribution",
        hole=0.52,
    )
    fig.update_layout(
        paper_bgcolor="#FFFFFF",
        margin=dict(t=42, b=12, l=12, r=12),
        height=330,
    )
    st.plotly_chart(_to_plain_plotly(fig), use_container_width=True)


def render_themes_chart(themes: List[Dict]):
    if not themes:
        st.info("No themes extracted yet.")
        return
    fig = px.bar(
        themes,
        x="unique_customer_count",
        y="theme_name",
        orientation="h",
        color="negative_ratio",
        color_continuous_scale="RdYlGn_r",
        labels={
            "unique_customer_count": "Unique Customers",
            "theme_name": "Theme",
            "negative_ratio": "Negative Ratio",
        },
        title="Top Customer Themes (by Unique Customers)",
    )
    fig.update_layout(
        yaxis=dict(autorange="reversed"),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        margin=dict(t=42, b=12, l=12, r=12),
        height=330,
    )
    st.plotly_chart(_to_plain_plotly(fig), use_container_width=True)


def render_priority_matrix(priorities: List[Dict]):
    if not priorities:
        st.info("No prioritized features yet. Run analysis to view the Impact vs. Effort matrix.")
        return
    rows = []
    for p in priorities:
        raw_score = p.get("pm_override_score") if p.get("pm_override_score") is not None else p["priority_score"]
        score = max(5.0, float(raw_score or 0.0))
        rows.append(
            {
                "Feature": p["feature_name"],
                "Impact": float(p["customer_impact"]),
                "Effort": float(p["implementation_effort"]),
                "Score": score,
                "Unique Customers": int(p["unique_customer_count"]),
                "Status": str(p["pm_approved"]).capitalize(),
            }
        )
    df = pd.DataFrame(rows)
    fig = px.scatter(
        df,
        x="Effort",
        y="Impact",
        size="Score",
        color="Status",
        color_discrete_map={"Approved": "#10B981", "Pending": "#4F46E5", "Rejected": "#EF4444"},
        hover_name="Feature",
        hover_data={"Score": ":.1f", "Unique Customers": True, "Effort": ":.1f", "Impact": ":.1f"},
        title="Impact vs. Effort Prioritization Matrix",
        size_max=38,
        range_x=[0, 10.5],
        range_y=[0, 10.5],
    )
    fig.add_hline(y=5.5, line_dash="dot", line_color="#CBD5E1")
    fig.add_vline(x=5.5, line_dash="dot", line_color="#CBD5E1")
    fig.update_layout(
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        margin=dict(t=42, b=16, l=12, r=12),
        height=370,
    )
    st.plotly_chart(_to_plain_plotly(fig), use_container_width=True)
