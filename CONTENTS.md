# 📑 Documentation Contents

Welcome to the Multi-Agent DevOps Incident Analysis Suite documentation. This page serves as a comprehensive guide to all available resources.

---

## 🚀 Quick Start

**New to this project?** Start here:

1. [README.md](README.md) - Project overview, installation, and basic usage
2. [Getting Started](#getting-started) - Step-by-step setup guide
3. [Running the App](#running-the-app) - How to launch the application

---

## 📚 Main Documentation Files

### Overview & Setup
- **[README.md](README.md)** - Complete project overview, features, installation, and configuration
- **[AGENTS.md](AGENTS.md)** - Deep dive into each agent, their architecture, and how to extend them
- **[CONTENTS.md](CONTENTS.md)** - This file; documentation index and navigation guide

---

## 📖 Sections

### Getting Started

#### Installation & Setup
- [Installation Steps](#installation-steps)
- [Virtual Environment Setup](#virtual-environment-setup)
- [Dependency Installation](#dependency-installation)
- [Environment Configuration](#environment-configuration)

#### Running the App
- [Launch Streamlit](#launch-streamlit)
- [Access the Web UI](#access-the-web-ui)
- [First Analysis](#first-analysis)

### Agent Documentation

#### Individual Agents
Learn about each agent's purpose, configuration, and usage:

- **[Log Classifier Agent](AGENTS.md#1-log-classifier-agent)** - Parse and classify incidents from logs
  - Input/Output specifications
  - Configuration details
  - Usage examples
  - Integration points

- **[Remediation Agent](AGENTS.md#2-remediation-agent)** - Generate fix steps and root causes
  - Data models
  - LLM configuration
  - Error handling
  - Integration with workflow

- **[Cookbook Agent](AGENTS.md#3-cookbook-agent)** - Build incident response playbooks
  - Phase-based organization
  - Markdown output
  - Integration details
  - Customization

- **[Notifier Agent](AGENTS.md#4-notifier-agent)** - Send Slack notifications
  - Slack integration setup
  - Configuration
  - Error handling
  - Message formatting

- **[JIRA Agent](AGENTS.md#5-jira-agent)** - Create JIRA tickets
  - JIRA integration setup
  - Ticket creation logic
  - Filtering and mapping
  - Configuration examples

#### Agent Architecture
- [Data Flow Across Agents](AGENTS.md#data-flow-across-agents) - How agents communicate
- [State Structure](AGENTS.md#state-structure) - Data model for workflow
- [Extension Guide](AGENTS.md#extension-guide) - Create and modify agents
- [Debugging Agents](AGENTS.md#debugging-agents) - Troubleshooting common issues

### Configuration

#### Environment Variables
- [API Keys Setup](#api-keys-setup)
  - OpenAI API key
  - Slack bot token
  - JIRA credentials
  
- [Slack Integration](README.md#slack-integration) - Channel configuration
- [JIRA Integration](README.md#jira-integration) - Project key setup
- [Streamlit Configuration](#streamlit-configuration)

### Usage Guide

#### Basic Usage
- [Upload Logs](#upload-logs)
- [Analyze Logs](#analyze-logs)
- [Review Results](#review-results)

#### Advanced Features
- [Batch Processing](#batch-processing)
- [Custom Workflows](#custom-workflows)
- [Integration with External Tools](#integration-with-external-tools)

### Troubleshooting

#### Common Issues
- [Streamlit Not Found](README.md#streamlit-not-found) - Module not found errors
- [Import Errors](README.md#module-import-errors) - Missing dependencies
- [API Connection Errors](README.md#api-connection-errors) - API credential issues
- [Port Already in Use](README.md#port-already-in-use) - Port conflicts

#### Debugging
- [Enable Logging](AGENTS.md#enable-logging)
- [Test Individual Agents](AGENTS.md#test-individual-agent)
- [Check Configuration](#check-configuration)

### Reference

#### Project Structure
```
outskill/
├── app.py                      # Main Streamlit application
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables
├── README.md                   # Project overview
├── AGENTS.md                   # Agent documentation
├── CONTENTS.md                 # This file
│
├── agents/                     # Agent implementations
│   ├── log_classifier.py       # Log analysis
│   ├── remediation.py          # Remediation mapping
│   ├── cookbook.py             # Playbook generation
│   ├── notifier.py             # Slack notifications
│   └── jira_agent.py           # JIRA integration
│
├── graph/                      # Orchestration
│   └── orchestrator.py         # LangGraph workflow
│
└── sample_logs/                # Test data
```

#### Dependencies
- [Core Libraries](#core-libraries)
- [LangChain Stack](#langchain-stack)
- [Integration Libraries](#integration-libraries)
- [Utilities](#utilities)

See [requirements.txt](requirements.txt) for the complete list with versions.

#### Data Models

**Incident Model** ([Log Classifier](AGENTS.md#data-model))
```python
{
  "timestamp": str,
  "service": str,
  "severity": "LOW|MEDIUM|HIGH|CRITICAL",
  "category": str,
  "message": str,
  "raw": str
}
```

**Remediation Model** ([Remediation Agent](AGENTS.md#data-model-1))
```python
{
  "incident_index": int,
  "root_cause": str,
  "fix_steps": List[str],
  "rationale": str
}
```

#### API Endpoints

The application provides a web interface at `http://localhost:8501` with the following sections:

- 📋 **Incidents** - JSON display of detected incidents
- 🩹 **Remediations** - Suggested fixes for each incident
- 📘 **Cookbook** - Markdown incident response playbook
- 📣 **Slack** - Notification status
- 🎫 **JIRA Tickets** - Created ticket links

---

## 🔧 How-To Guides

### Installation Steps

1. Clone or download the project
2. Navigate to project directory: `cd outskill`
3. Create virtual environment: `python -m venv .venv`
4. Activate environment:
   - Windows: `.venv\Scripts\activate.bat`
   - macOS/Linux: `source .venv/bin/activate`
5. Install dependencies: `pip install -r requirements.txt`
6. Configure `.env` file with API credentials

### API Keys Setup

#### OpenAI API Key
1. Go to https://platform.openai.com/api-keys
2. Create new secret key
3. Add to `.env`: `OPENAI_API_KEY=sk-...`

#### Slack Bot Token
1. Create app at https://api.slack.com/apps
2. Add `chat:write` scope
3. Install to workspace
4. Copy bot token to `.env`: `SLACK_BOT_TOKEN=xoxb-...`

#### JIRA API Token
1. Go to https://id.atlassian.com/manage-profile/security/api-tokens
2. Create new token
3. Add credentials to `.env`:
   ```
   JIRA_SERVER=https://jira.example.com
   JIRA_EMAIL=user@example.com
   JIRA_API_TOKEN=...
   ```

### Launch Streamlit

**Activate virtual environment first:**
```bash
# Windows
.venv\Scripts\activate.bat

# macOS/Linux
source .venv/bin/activate
```

**Then run:**
```bash
python -m streamlit run app.py
```

### Access the Web UI

1. Application starts at: **http://localhost:8501**
2. Network access: **http://[your-ip]:8501**
3. Streamlit terminal shows network URL

### First Analysis

1. **Upload or paste logs** - Use file uploader or text area
2. **Click Analyze** - Agents process logs
3. **Review results**:
   - Check detected incidents
   - Review suggested remediations
   - Read incident playbook
   - Check Slack notification status
   - View JIRA tickets created

---

## 📋 Feature Overview

### Log Classification
- Automatic incident detection
- Severity assessment (LOW, MEDIUM, HIGH, CRITICAL)
- Category identification (OOM, Network, Auth, DB, Disk, etc.)
- Noise filtering (INFO, DEBUG logs excluded)

### Remediation Generation
- Root cause analysis
- Step-by-step fix procedures
- CLI commands and code snippets
- Practical rationale

### Playbook Generation
- Phase-based organization (Immediate → Prevention)
- Markdown formatting
- Actionable checklists
- Best practices

### Notifications
- Real-time Slack alerts
- JIRA ticket creation
- Severity-based filtering
- Automatic incident tracking

---

## 🤝 Integration Workflows

### With Slack
```
Logs → Analysis → Slack Notification → Team Alert
```

### With JIRA
```
HIGH/CRITICAL Incidents → Remediation Analysis → JIRA Ticket Creation
```

### Full Workflow
```
Logs → Classify → Remediate → Playbook → Slack & JIRA
```

---

## 📞 Support

### Getting Help

1. **Setup Issues** - See [README.md Installation](README.md#installation)
2. **Agent Questions** - Check [AGENTS.md](AGENTS.md)
3. **Configuration** - Review [Environment Variables](README.md#configuration)
4. **Troubleshooting** - See [README.md Troubleshooting](README.md#troubleshooting)

### Common Resources

- [Streamlit Documentation](https://docs.streamlit.io)
- [LangChain Documentation](https://python.langchain.com)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph)
- [Slack API Documentation](https://api.slack.com)
- [JIRA API Documentation](https://developer.atlassian.com/cloud/jira)

### Reporting Issues

When reporting issues, include:
- Python version
- Virtual environment info
- Error messages (full stack trace)
- Steps to reproduce
- Environment variables (without secrets)

---

## 🎯 Development

### Project Architecture

```
Multi-Agent System
├── Logs Input
├── Agent Pipeline
│   ├── Classifier → Incidents
│   ├── Remediator → Fixes
│   ├── Cookbook → Playbook
│   ├── Notifier → Slack
│   └── JIRA Agent → Tickets
└── Web Interface (Streamlit)
```

### Key Technologies

- **LLM**: OpenAI GPT-4o-mini
- **Orchestration**: LangGraph
- **Framework**: LangChain
- **UI**: Streamlit
- **Integrations**: Slack SDK, JIRA REST API

### Development Topics

- [Creating New Agents](AGENTS.md#creating-a-new-agent)
- [Modifying Workflows](AGENTS.md#modifying-llm-configuration)
- [Testing Agents](AGENTS.md#test-individual-agent)
- [Extending Functionality](#extending-functionality)

---

## 📅 Documentation Maintenance

**Last Updated**: June 13, 2026

**Version**: 1.0

**Related Files**:
- [README.md](README.md) - Project overview
- [AGENTS.md](AGENTS.md) - Agent architecture
- [requirements.txt](requirements.txt) - Dependencies

---

## 📌 Quick Links Reference

| Document | Purpose | Audience |
|----------|---------|----------|
| [README.md](README.md) | Setup & overview | Everyone |
| [AGENTS.md](AGENTS.md) | Technical details | Developers |
| [CONTENTS.md](CONTENTS.md) | Navigation hub | Everyone |
| [requirements.txt](requirements.txt) | Dependencies | Setup |
| [app.py](app.py) | Main application | Developers |
| [graph/orchestrator.py](graph/orchestrator.py) | Workflow logic | Developers |

---

**Start with [README.md](README.md) if you're new to this project!**
