"""Streamlit entrypoint for PrismPM — AI Product Manager Copilot."""

import os
import httpx
import streamlit as st
from frontend.dashboard import render_dashboard

API_URL = os.getenv("PRISMPM_API_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="PrismPM — AI Product Manager Copilot", layout="wide")


def api_call(method: str, path: str, **kwargs):
    headers = kwargs.pop("headers", {})
    token = st.session_state.get("token")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        with httpx.Client(timeout=30.0) as client:
            resp = client.request(method, f"{API_URL}{path}", headers=headers, **kwargs)
        if resp.status_code >= 400:
            detail = resp.json().get("detail", resp.text) if "application/json" in resp.headers.get("content-type", "") else resp.text
            st.error(f"API Error ({resp.status_code}): {detail}")
            return None
        return resp.json()
    except Exception as exc:
        st.error(f"Cannot reach PrismPM backend at {API_URL}: {exc}")
        return None


def main():
    st.title("PrismPM — AI Product Manager Copilot")
    st.caption("Evidence-grounded customer intelligence, human-in-the-loop prioritization, PRDs, and roadmaps.")

    if "token" not in st.session_state:
        st.session_state["token"] = None
        st.session_state["user"] = None

    # --- AUTH SCREEN ---
    if not st.session_state["token"]:
        tab_login, tab_reg = st.tabs(["Sign In", "Create Account"])
        with tab_login:
            with st.form("login_form"):
                email = st.text_input("Email")
                password = st.text_input("Password", type="password")
                if st.form_submit_button("Sign In"):
                    res = api_call("POST", "/auth/login", json={"email": email, "password": password})
                    if res:
                        st.session_state["token"] = res["access_token"]
                        st.session_state["user"] = res["user"]
                        st.experimental_rerun()
        with tab_reg:
            with st.form("register_form"):
                name = st.text_input("Full Name")
                email = st.text_input("Email")
                password = st.text_input("Password (min 6 chars)", type="password")
                if st.form_submit_button("Register"):
                    res = api_call("POST", "/auth/register", json={"name": name, "email": email, "password": password})
                    if res:
                        st.session_state["token"] = res["access_token"]
                        st.session_state["user"] = res["user"]
                        st.experimental_rerun()
        return

    # --- SIDEBAR: WORKSPACE MANAGEMENT ---
    user = st.session_state["user"]
    st.sidebar.markdown(f"**Signed in as:** {user['name']} ({user['email']})")
    if st.sidebar.button("Sign Out"):
        st.session_state["token"] = None
        st.session_state["user"] = None
        st.experimental_rerun()

    workspaces = api_call("GET", "/workspaces") or []
    if not workspaces:
        st.warning("No workspaces found. Create one in the sidebar.")
        selected_ws_id = None
    else:
        ws_names = [w["workspace_name"] for w in workspaces]
        chosen_name = st.sidebar.selectbox("Active Workspace", ws_names)
        selected_ws = next(w for w in workspaces if w["workspace_name"] == chosen_name)
        selected_ws_id = selected_ws["workspace_id"]

    with st.sidebar.expander("New Workspace"):
        with st.form("new_ws_form"):
            ws_name = st.text_input("Workspace Name")
            ws_desc = st.text_input("Description (optional)")
            if st.form_submit_button("Create Workspace") and ws_name.strip():
                created = api_call("POST", "/workspaces", json={"workspace_name": ws_name.strip(), "description": ws_desc})
                if created:
                    st.success(f"Created {created['workspace_name']}")
                    st.experimental_rerun()

    if selected_ws_id:
        render_dashboard(api_call, selected_ws_id)


if __name__ == "__main__":
    main()
