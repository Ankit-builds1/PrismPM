"""LangGraph workflow builder and runner."""

from orchestration.nodes import feature_node, prioritization_node, sentiment_node, theme_node
from orchestration.state import CopilotState


def build_workflow():
    """Compile the LangGraph StateGraph for PrismPM analysis."""
    try:
        from langgraph.graph import END, StateGraph

        graph = StateGraph(CopilotState)
        graph.add_node("sentiment", sentiment_node)
        graph.add_node("themes", theme_node)
        graph.add_node("features", feature_node)
        graph.add_node("prioritize", prioritization_node)

        graph.set_entry_point("sentiment")
        graph.add_edge("sentiment", "themes")
        graph.add_edge("themes", "features")
        graph.add_edge("features", "prioritize")
        graph.add_edge("prioritize", END)
        return graph.compile()
    except Exception:
        return None


def run_analysis_workflow(initial_state: CopilotState) -> CopilotState:
    """Execute the LangGraph workflow (with sequential fallback if langgraph is unavailable)."""
    app = build_workflow()
    if app is not None:
        return app.invoke(initial_state)

    state = sentiment_node(initial_state)
    state = theme_node(state)
    state = feature_node(state)
    state = prioritization_node(state)
    return state
