"""Reusable Plotly charts and UI helper components for PrismPM."""

from typing import Dict, List
import plotly.express as px
import streamlit as st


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
        hole=0.45,
    )
    fig.update_layout(margin=dict(t=40, b=10, l=10, r=10), height=320)
    st.plotly_chart(fig, use_container_width=True)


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
    fig.update_layout(yaxis=dict(autorange="reversed"), margin=dict(t=40, b=10, l=10, r=10), height=340)
    st.plotly_chart(fig, use_container_width=True)


def render_priority_matrix(priorities: List[Dict]):
    if not priorities:
        return
    rows = []
    for p in priorities:
        score = p.get("pm_override_score") if p.get("pm_override_score") is not None else p["priority_score"]
        rows.append(
            {
                "Feature": p["feature_name"],
                "Impact": p["customer_impact"],
                "Effort": p["implementation_effort"],
                "Score": score,
                "Unique Customers": p["unique_customer_count"],
                "Status": p["pm_approved"],
            }
        )
    fig = px.scatter(
        rows,
        x="Effort",
        y="Impact",
        size="Score",
        color="Status",
        hover_name="Feature",
        title="Impact vs. Effort Prioritization Matrix",
        size_max=36,
    )
    fig.update_layout(margin=dict(t=40, b=10, l=10, r=10), height=360)
    st.plotly_chart(fig, use_container_width=True)
