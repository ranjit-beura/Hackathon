from typing import TypedDict, List
from langgraph.graph import StateGraph, END
from agents.log_classifier import classify_logs
from agents.remediation import map_remediations
from agents.cookbook import build_cookbook
from agents.notifier import notify_slack
from agents.jira_agent import create_jira_tickets

class State(TypedDict):
    logs: str
    incidents: List[dict]
    remediations: List[dict]
    cookbook: str
    slack_status: str
    jira_tickets: List[str]

def n_classify(s: State):
    return {"incidents": classify_logs(s["logs"])}

def n_remediate(s: State):
    return {"remediations": map_remediations(s["incidents"])}

def n_cookbook(s: State):
    return {"cookbook": build_cookbook(s["incidents"], s["remediations"])}

def n_notify(s: State):
    summary = f"{len(s['incidents'])} incidents detected."
    return {"slack_status": notify_slack(summary, s["cookbook"])}

def n_jira(s: State):
    return {"jira_tickets": create_jira_tickets(s["incidents"], s["remediations"])}

def build_graph():
    g = StateGraph(State)
    g.add_node("classify", n_classify)
    g.add_node("remediate", n_remediate)
    g.add_node("cookbook", n_cookbook)
    g.add_node("notify", n_notify)
    g.add_node("jira", n_jira)

    g.set_entry_point("classify")
    g.add_edge("classify", "remediate")
    g.add_edge("remediate", "cookbook")
    g.add_edge("cookbook", "notify")
    g.add_edge("notify", "jira")
    g.add_edge("jira", END)
    return g.compile()