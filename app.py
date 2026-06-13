import streamlit as st
from dotenv import load_dotenv
from graph.orchestrator import build_graph

load_dotenv()
st.set_page_config(page_title="DevOps Incident Suite", layout="wide")
st.title("🛠️ Multi-Agent DevOps Incident Analysis Suite")

uploaded = st.file_uploader("Upload ops log file (.log/.txt)", type=["log", "txt"])
pasted = st.text_area("…or paste logs here", height=200)

if st.button("Analyze") and (uploaded or pasted):
    logs = uploaded.read().decode("utf-8", errors="ignore") if uploaded else pasted
    with st.spinner("Agents working…"):
        graph = build_graph()
        result = graph.invoke({"logs": logs})

    st.subheader("📋 Incidents")
    st.json(result["incidents"])

    st.subheader("🩹 Remediations")
    st.json(result["remediations"])

    st.subheader("📘 Cookbook")
    st.markdown(result["cookbook"])

    st.subheader("📣 Slack")
    st.write(result["slack_status"])

    st.subheader("🎫 JIRA Tickets")
    st.write(result["jira_tickets"])