# 🤖 Agent Architecture Documentation

This document provides detailed information about each agent in the Multi-Agent DevOps Incident Analysis Suite, including their responsibilities, inputs/outputs, configuration, and usage patterns.

## Overview

The system consists of five specialized agents that work together in a coordinated workflow:

```
classify_logs() → map_remediations() → build_cookbook() → notify_slack() → create_jira_tickets()
```

Each agent is responsible for a specific stage in the incident analysis and response pipeline.

---

## 1. Log Classifier Agent

**File**: `agents/log_classifier.py`

**Purpose**: Analyzes operational logs to detect, extract, and classify incidents.

### Responsibility

- Parse raw operational logs
- Identify distinct incidents and anomalies
- Extract incident metadata (timestamp, service, severity, category)
- Filter noise (INFO, DEBUG level logs)
- Group related log lines into coherent incidents

### Input/Output Specifications

#### Input
```python
logs: str  # Raw log content (text)
```

#### Output
```python
List[dict]  # Array of incident dictionaries

# Example incident structure:
{
    "timestamp": "2026-06-13T10:15:30Z",
    "service": "api-gateway",
    "severity": "HIGH",
    "category": "OOM",
    "message": "Out of memory error in request handler",
    "raw": "[ERROR] 2026-06-13T10:15:30Z api-gateway: java.lang.OutOfMemoryError: heap space"
}
```

### Data Model

The agent uses Pydantic models for structured output validation:

```python
class Incident(BaseModel):
    timestamp: str              # ISO format timestamp
    service: str                # Service/component name
    severity: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    category: str               # Category: OOM, Network, Auth, DB, Disk, etc.
    message: str                # Summary (short, human-readable)
    raw: str                    # Raw log line(s)

class IncidentList(BaseModel):
    incidents: List[Incident]
```

### Configuration

| Environment Variable | Required | Default | Description |
|---|---|---|---|
| `OPENAI_API_KEY` | Yes | - | OpenAI API key for LLM access |

### LLM Configuration

- **Model**: `gpt-4o-mini`
- **Temperature**: `0` (deterministic output)
- **Structured Output**: Enabled (via `with_structured_output()`)

### System Prompt

```
You are a senior SRE log analyst. Parse the given ops logs, 
extract distinct incidents, classify severity and category. 
Ignore INFO/DEBUG noise. Group related lines into a single incident.
```

### Implementation Details

```python
def classify_logs(logs: str) -> List[dict]:
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    structured = llm.with_structured_output(IncidentList)
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "SRE log analyst prompt..."),
        ("human", "Logs:\n```\n{logs}\n```")
    ])
    
    result = structured.invoke(prompt.format_messages(logs=logs[:15000]))
    return [i.model_dump() for i in result.incidents]
```

### Key Features

- **Input Limit**: Truncates logs to 15,000 characters for API efficiency
- **Structured Output**: Uses Pydantic validation for guaranteed output format
- **Severity Classification**: Automatically assigns severity levels
- **Category Detection**: Identifies incident types (OOM, Network, Auth, etc.)

### Error Handling

- Returns empty list if no incidents found
- Invalid structured output is validated by Pydantic
- LLM errors propagate to orchestrator

### Usage Example

```python
from agents.log_classifier import classify_logs

logs = """
2026-06-13 10:15:30 ERROR api-gateway: OutOfMemoryError: heap space
2026-06-13 10:15:31 ERROR db-service: Connection timeout to postgres
2026-06-13 10:15:32 INFO scheduler: Task completed
"""

incidents = classify_logs(logs)
# Returns:
# [
#     {
#         "timestamp": "2026-06-13T10:15:30Z",
#         "service": "api-gateway",
#         "severity": "HIGH",
#         "category": "OOM",
#         ...
#     },
#     {
#         "timestamp": "2026-06-13T10:15:31Z",
#         "service": "db-service",
#         "severity": "MEDIUM",
#         "category": "Network",
#         ...
#     }
# ]
```

### Integration with Workflow

- **Upstream**: Entry point of the workflow
- **Downstream**: Output fed to Remediation Agent
- **State Field**: Populates `state["incidents"]`

---

## 2. Remediation Agent

**File**: `agents/remediation.py`

**Purpose**: Maps root causes and generates fix steps for classified incidents.

### Responsibility

- Analyze each incident to identify root cause
- Generate concrete fix steps (CLI commands, code snippets, etc.)
- Provide rationale for recommended fixes
- Link remediation to specific incidents

### Input/Output Specifications

#### Input
```python
incidents: list  # Output from Log Classifier Agent
```

#### Output
```python
List[dict]  # Array of remediation dictionaries

# Example remediation structure:
{
    "incident_index": 0,
    "root_cause": "Heap memory exhaustion due to memory leak in request handler",
    "fix_steps": [
        "Stop affected pod: kubectl delete pod api-gateway-xyz",
        "Check memory usage: jstat -gc -h20 {pid}",
        "Review recent code changes in handler.go",
        "Deploy patched version: kubectl apply -f deployment.yaml"
    ],
    "rationale": "The leak causes gradual memory accumulation. Stopping the pod triggers graceful restart."
}
```

### Data Model

```python
class Remediation(BaseModel):
    incident_index: int         # Index mapping to incidents list
    root_cause: str             # Analysis of probable root cause
    fix_steps: List[str]        # Ordered list of actionable steps
    rationale: str              # Explanation of fix approach

class RemediationList(BaseModel):
    remediations: List[Remediation]
```

### Configuration

| Environment Variable | Required | Default | Description |
|---|---|---|---|
| `OPENAI_API_KEY` | Yes | - | OpenAI API key for LLM access |

### LLM Configuration

- **Model**: `gpt-4o-mini`
- **Temperature**: `0.2` (slightly creative, deterministic baseline)
- **Structured Output**: Enabled

### System Prompt

```
You are an SRE remediation expert. For each incident, give probable 
root cause, concrete fix steps (CLI/code where useful), and short rationale.
```

### Implementation Details

```python
def map_remediations(incidents: list) -> list:
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)
    structured = llm.with_structured_output(RemediationList)
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "SRE remediation expert prompt..."),
        ("human", "Incidents JSON:\n{incidents}")
    ])
    
    result = structured.invoke(prompt.format_messages(incidents=incidents))
    return [r.model_dump() for r in result.remediations]
```

### Key Features

- **Index Mapping**: Links remediations to specific incidents via `incident_index`
- **Practical Steps**: Includes CLI commands and operational procedures
- **Rationale**: Explains the why behind each fix
- **Flexible Temperature**: 0.2 allows some creativity while maintaining consistency

### Error Handling

- Validates incident_index matches length of incidents
- Empty fix_steps returns as empty list
- LLM errors propagate to orchestrator

### Usage Example

```python
from agents.remediation import map_remediations

incidents = [
    {
        "service": "api-gateway",
        "severity": "HIGH",
        "category": "OOM",
        "message": "Out of memory error",
        "raw": "[ERROR] OutOfMemoryError: heap space"
    }
]

remediations = map_remediations(incidents)
# Returns:
# [
#     {
#         "incident_index": 0,
#         "root_cause": "Memory leak in request handler...",
#         "fix_steps": ["...", "...", "..."],
#         "rationale": "..."
#     }
# ]
```

### Integration with Workflow

- **Upstream**: Receives incidents from Log Classifier
- **Downstream**: Output consumed by Cookbook Agent
- **State Field**: Populates `state["remediations"]`

---

## 3. Cookbook Agent

**File**: `agents/cookbook.py`

**Purpose**: Generates comprehensive incident response playbooks and checklists.

### Responsibility

- Synthesize incidents and remediations into structured playbook
- Organize response procedures by phase (Immediate, Diagnostic, Fix, Verification, Prevention)
- Create Markdown-formatted documentation
- Provide actionable checklist for on-call engineers

### Input/Output Specifications

#### Input
```python
incidents: list      # Output from Log Classifier
remediations: list   # Output from Remediation Agent
```

#### Output
```python
str  # Markdown-formatted cookbook

# Example output structure:
# # Incident Response Cookbook
# 
# ## Immediate Actions
# - Alert team members...
# 
# ## Diagnostics
# - Check service health...
# 
# ## Fixes
# - Execute remediation steps...
# 
# ## Verification
# - Confirm service recovery...
# 
# ## Prevention
# - Implement monitoring...
```

### Configuration

| Environment Variable | Required | Default | Description |
|---|---|---|---|
| `OPENAI_API_KEY` | Yes | - | OpenAI API key for LLM access |

### LLM Configuration

- **Model**: `gpt-4o-mini`
- **Temperature**: `0.3` (balanced between structure and readability)
- **No Structured Output**: Returns plain text Markdown

### System Prompt

```
You produce an actionable incident-response checklist in Markdown. 
Use sections: Immediate Actions, Diagnostics, Fixes, Verification, Prevention.
```

### Implementation Details

```python
def build_cookbook(incidents: list, remediations: list) -> str:
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Incident-response cookbook prompt..."),
        ("human", "Incidents:\n{incidents}\n\nRemediations:\n{remediations}")
    ])
    
    return llm.invoke(prompt.format_messages(
        incidents=incidents, remediations=remediations
    )).content
```

### Key Features

- **Phase-Based Organization**: Structures response in clear phases
- **Markdown Format**: Easy to read and render in web UI
- **Actionable Content**: Includes checklists and procedures
- **Text Output**: Direct string for display in Streamlit

### Error Handling

- Returns empty string if LLM fails
- No validation—content is human-readable text
- Truncation handled by Slack agent (see below)

### Usage Example

```python
from agents.cookbook import build_cookbook

incidents = [...]
remediations = [...]

cookbook = build_cookbook(incidents, remediations)
# Returns markdown like:
# # Emergency Response Checklist
# ## Phase 1: Immediate Actions
# - [ ] Notify on-call lead...
# ...
```

### Integration with Workflow

- **Upstream**: Receives from Log Classifier and Remediation agents
- **Downstream**: Consumed by Notifier and displayed in UI
- **State Field**: Populates `state["cookbook"]`

---

## 4. Notifier Agent

**File**: `agents/notifier.py`

**Purpose**: Sends incident summaries and playbooks to Slack.

### Responsibility

- Post incident alerts to configured Slack channel
- Format messages with summary and cookbook excerpt
- Handle Slack API errors gracefully
- Provide feedback on notification status

### Input/Output Specifications

#### Input
```python
summary: str    # Brief incident summary (e.g., "5 incidents detected")
cookbook: str   # Full cookbook Markdown (will be truncated)
```

#### Output
```python
str  # Status message

# Example outputs:
"Posted to Slack (ts=1234567890.123456)"
"Slack skipped (no token)."
"Slack error: channel_not_found"
```

### Configuration

| Environment Variable | Required | Default | Description |
|---|---|---|---|
| `SLACK_BOT_TOKEN` | No | - | Slack bot token (xoxb-...) |
| `SLACK_CHANNEL` | No | `#incidents` | Target Slack channel |

### Implementation Details

```python
def notify_slack(summary: str, cookbook: str) -> str:
    token = os.getenv("SLACK_BOT_TOKEN")
    channel = os.getenv("SLACK_CHANNEL", "#incidents")
    
    if not token:
        return "Slack skipped (no token)."
    
    client = WebClient(token=token)
    
    try:
        text = f"*🚨 Incident Report*\n{summary}\n\n*Cookbook (excerpt):*\n{cookbook[:2500]}"
        resp = client.chat_postMessage(
            channel=channel, 
            text=text, 
            mrkdwn=True
        )
        return f"Posted to Slack (ts={resp['ts']})"
    except SlackApiError as e:
        return f"Slack error: {e.response['error']}"
```

### Key Features

- **Graceful Degradation**: Works without token (skips silently)
- **Character Limit**: Truncates cookbook to 2500 characters
- **Markdown Support**: Enables `mrkdwn=True` for formatting
- **Error Handling**: Catches and reports Slack API errors
- **Timestamp Tracking**: Returns message timestamp for audit

### Configuration Examples

#### Setup Slack Bot

1. Create bot in Slack Workspace at https://api.slack.com/apps
2. Add `chat:write` OAuth scope
3. Install bot to workspace
4. Copy `Bot User OAuth Token`

#### Environment Setup

```bash
export SLACK_BOT_TOKEN=xoxb-your-token-here
export SLACK_CHANNEL=#incidents
```

### Error Handling

- **No Token**: Returns graceful skip message
- **Channel Not Found**: Slack error message returned
- **Permissions**: Auth errors returned
- **Network Issues**: Slack SDK exceptions caught and reported

### Usage Example

```python
from agents.notifier import notify_slack

summary = "3 incidents detected: OOM, Network, DB Connection"
cookbook = "# Incident Response...\n\n## Actions...\n..."

status = notify_slack(summary, cookbook)
print(status)  # "Posted to Slack (ts=1234567890.123456)"
```

### Integration with Workflow

- **Upstream**: Receives from Cookbook Agent (indirectly) and Orchestrator
- **Downstream**: Final notification stage
- **State Field**: Populates `state["slack_status"]`

### Slack Message Format

```
🚨 Incident Report
3 incidents detected.

Cookbook (excerpt):
# Emergency Response Checklist
...
```

---

## 5. JIRA Agent

**File**: `agents/jira_agent.py`

**Purpose**: Creates JIRA tickets for high-severity incidents.

### Responsibility

- Filter incidents by severity (HIGH, CRITICAL only)
- Create JIRA tickets with structured descriptions
- Link incidents to remediations
- Return ticket keys for tracking

### Input/Output Specifications

#### Input
```python
incidents: list      # Output from Log Classifier
remediations: list   # Output from Remediation Agent
```

#### Output
```python
List[str]  # Array of JIRA ticket keys

# Example outputs:
["OPS-1234", "OPS-1235"]
["JIRA skipped (missing credentials)."]
["No HIGH/CRITICAL incidents to ticket."]
```

### Configuration

| Environment Variable | Required | Default | Description |
|---|---|---|---|
| `JIRA_SERVER` | No | - | JIRA server URL (https://jira.example.com) |
| `JIRA_EMAIL` | No | - | JIRA user email for API auth |
| `JIRA_API_TOKEN` | No | - | JIRA API token (generate from account settings) |
| `JIRA_PROJECT_KEY` | No | `OPS` | Project key for ticket creation |

### Implementation Details

```python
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
        # Only HIGH and CRITICAL incidents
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
```

### Key Features

- **Selective Filtering**: Only HIGH and CRITICAL incidents become tickets
- **Remediation Linking**: Includes root cause and fix steps in description
- **Graceful Degradation**: Works without credentials (skips silently)
- **Index Mapping**: Correlates incidents with remediations
- **Structured Description**: Uses JIRA wiki markup for formatting

### JIRA Ticket Format

```
Summary: [HIGH] api-gateway: OutOfMemoryError in request handler

Description:
*Service:* api-gateway
*Category:* OOM
*Severity:* HIGH
*Message:* Out of memory error in request handler

*Root Cause:* Memory leak in connection pooling logic
*Fix Steps:*
- Stop affected pods
- Review connection pool configuration
- Deploy patched version
```

### Configuration Examples

#### Generate JIRA API Token

1. Go to https://id.atlassian.com/manage-profile/security/api-tokens
2. Click "Create API token"
3. Copy the token value

#### Environment Setup

```bash
export JIRA_SERVER=https://jira.company.com
export JIRA_EMAIL=engineer@company.com
export JIRA_API_TOKEN=your_token_here
export JIRA_PROJECT_KEY=OPS
```

### Error Handling

- **Missing Credentials**: Returns skip message without error
- **Authentication Failure**: JIRA exception propagates
- **Ticket Creation Failure**: Exception stops process (consider retry logic)
- **Invalid Project Key**: JIRA returns error
- **No Matching Incidents**: Returns informative message

### Usage Example

```python
from agents.jira_agent import create_jira_tickets

incidents = [
    {"severity": "HIGH", "service": "api-gateway", ...},
    {"severity": "LOW", "service": "logger", ...}  # Won't create ticket
]

remediations = [
    {"incident_index": 0, "root_cause": "...", "fix_steps": [...]}
]

tickets = create_jira_tickets(incidents, remediations)
print(tickets)  # ["OPS-1234"]
```

### Integration with Workflow

- **Upstream**: Receives from Orchestrator (final stage)
- **Downstream**: Terminal node in workflow
- **State Field**: Populates `state["jira_tickets"]`

---

## Data Flow Across Agents

```
┌─────────────────────────────────────────────────────────────────┐
│                         Raw Logs Input                          │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
                    ┌────────────────┐
                    │ Log Classifier │
                    │   (classify)   │
                    └────────┬───────┘
                             │
                      Incidents: [{}]
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
        ▼                    ▼                    ▼
   ┌─────────────┐  ┌──────────────┐    ┌──────────────┐
   │ Remediation │  │  Cookbook    │    │  JIRA Agent  │
   │  (remediate)│  │   (cookbook) │    │  (jira)      │
   └─────┬───────┘  └──────┬───────┘    └──────┬───────┘
         │                 │                    │
   Remediations: [{}]  Cookbook: str       Tickets: [str]
         │                 │
         └────────┬────────┘
                  │
        ┌─────────▼──────────┐
        │  Notifier (notify) │
        │   → Slack Message  │
        └────────────────────┘
```

### State Structure

The orchestrator maintains this state throughout the workflow:

```python
class State(TypedDict):
    logs: str                      # Input: raw logs
    incidents: List[dict]          # Classifier output
    remediations: List[dict]       # Remediation output
    cookbook: str                  # Cookbook output
    slack_status: str              # Notifier output
    jira_tickets: List[str]        # JIRA output
```

---

## Extension Guide

### Creating a New Agent

1. **Create agent file**: `agents/my_agent.py`

```python
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

def my_agent(input_data) -> output_type:
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    prompt = ChatPromptTemplate.from_messages([...])
    result = llm.invoke(prompt.format_messages(data=input_data))
    return result.content
```

2. **Add to orchestrator**: `graph/orchestrator.py`

```python
from agents.my_agent import my_agent

def n_my_agent(s: State):
    return {"my_output": my_agent(s["incidents"])}

g.add_node("my_agent", n_my_agent)
g.add_edge("cookbook", "my_agent")
```

3. **Update State**: Add output field to `State` TypedDict

4. **Update UI**: Add display in `app.py`

```python
st.subheader("My Output")
st.json(result["my_output"])
```

### Modifying LLM Configuration

Each agent can use different models or parameters:

```python
# Use different model
llm = ChatOpenAI(model="gpt-4-turbo", temperature=0.5)

# Use different provider
from langchain_anthropic import ChatAnthropic
llm = ChatAnthropic(model="claude-3-opus", temperature=0)
```

---

## Debugging Agents

### Enable Logging

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Test Individual Agent

```python
from agents.log_classifier import classify_logs

logs = """[ERROR] 2026-06-13 OutOfMemoryError"""
result = classify_logs(logs)
print(result)
```

### Common Issues

| Issue | Solution |
|-------|----------|
| "No module named langchain_openai" | `pip install langchain-openai` |
| KeyError in output | Check LLM structured output validation |
| Empty results | Verify input format and LLM API key |
| JIRA/Slack fails silently | Check environment variables |

---

**Last Updated**: June 13, 2026
