import os
from jira import JIRA

def create_jira_tickets(incidents: list, remediations: list) -> list:
    server = os.getenv("JIRA_SERVER")
    email = os.getenv("JIRA_EMAIL")
    token = os.getenv("JIRA_API_TOKEN")
    project = os.getenv("JIRA_PROJECT_KEY", "OPS")
    if not all([server, email, token]):
        return ["JIRA skipped (missing credentials)."]

    jira = JIRA(server=server, basic_auth=(email, token))
    created = []
    rem_map = {r["incident_index"]: r for r in remediations}

    for idx, inc in enumerate(incidents):
        if inc["severity"] not in ("HIGH", "CRITICAL"):
            continue
        rem = rem_map.get(idx, {})
        desc = (
            f"*Service:* {inc['service']}\n"
            f"*Category:* {inc['category']}\n"
            f"*Severity:* {inc['severity']}\n"
            f"*Message:* {inc['message']}\n\n"
            f"*Root Cause:* {rem.get('root_cause','N/A')}\n"
            f"*Fix Steps:*\n- " + "\n- ".join(rem.get("fix_steps", []))
        )
        issue = jira.create_issue(
            project=project,
            summary=f"[{inc['severity']}] {inc['service']}: {inc['message'][:80]}",
            description=desc,
            issuetype={"name": "Bug"},
        )
        created.append(issue.key)
    return created or ["No HIGH/CRITICAL incidents to ticket."]