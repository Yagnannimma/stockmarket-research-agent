import streamlit as st
from streamlit_ui.services.api import run_agent, get_agent_status, get_agent_logs

st.set_page_config(page_title="Agent Reasoning | Stock Market Agent", layout="wide")
st.title("Agent Reasoning")

if "access_token" not in st.session_state or st.session_state.access_token is None:
    st.warning("Please log in through the home page to access agent reasoning.")
    st.stop()

symbol = st.text_input("Analyze symbol", value="AAPL")
query = st.text_input("Optional query", value="Evaluate this stock for a conservative growth portfolio")
if st.button("Run workflow"):
    try:
        response = run_agent(symbol, query, st.session_state.access_token)
        st.success(f"Workflow started: {response['workflow_id']}")
        st.session_state.workflow_id = response["workflow_id"]
    except Exception as exc:
        st.error(str(exc))

workflow_id = st.session_state.get("workflow_id")
if workflow_id:
    try:
        status = get_agent_status(workflow_id, st.session_state.access_token)
        st.write(status)
        logs = get_agent_logs(workflow_id, st.session_state.access_token)
        st.subheader("Workflow logs")
        for item in logs:
            st.write(f"[{item['created_at']}] {item['agent_name']} — {item['status']}")
            if item.get("result"):
                st.write(item["result"])
    except Exception as exc:
        st.error(str(exc))
