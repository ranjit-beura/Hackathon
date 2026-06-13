# 🛠️ Multi-Agent DevOps Incident Analysis Suite

A powerful Streamlit-based application that uses LangGraph agents to automatically analyze operational logs, classify incidents, generate remediations, build incident cookbooks, notify Slack, and create JIRA tickets.

## Features

- **Log Analysis**: Upload or paste operational logs for automatic analysis
- **Incident Classification**: AI-powered detection and classification of incidents from logs
- **Automated Remediation**: Generate targeted remediation steps for detected incidents
- **Incident Cookbook**: Build comprehensive incident playbooks with best practices
- **Slack Integration**: Automatically notify Slack channels about detected incidents
- **JIRA Integration**: Create and link JIRA tickets for incident tracking
- **Multi-Agent Orchestration**: Coordinated workflow using LangGraph for complex incident analysis

## Architecture

The application uses a multi-agent architecture with the following workflow:

```
Logs Input → Classify → Remediate → Cookbook → Slack Notify → JIRA Tickets
```

### Agents

- **Log Classifier**: Analyzes logs and detects incidents using AI
- **Remediation Agent**: Maps remediations to classified incidents
- **Cookbook Agent**: Builds incident playbooks and best practices
- **Notifier**: Sends notifications to Slack with incident summaries
- **JIRA Agent**: Creates and manages JIRA tickets for incidents

## Project Structure

```
outskill/
├── app.py                      # Main Streamlit application
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables (not included)
├── README.md                   # This file
│
├── agents/                     # Agent implementations
│   ├── log_classifier.py       # Log analysis and incident detection
│   ├── remediation.py          # Remediation mapping
│   ├── cookbook.py             # Incident playbook generation
│   ├── notifier.py             # Slack notifications
│   └── jira_agent.py           # JIRA ticket creation
│
├── graph/                      # Orchestration
│   └── orchestrator.py         # LangGraph workflow orchestration
│
└── sample_logs/                # Sample log files for testing
```

## Installation

### Prerequisites

- Python 3.8+
- pip package manager
- Virtual environment (recommended)

### Setup Instructions

1. **Clone or download the project**
   ```bash
   cd outskill
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv .venv
   ```

3. **Activate the virtual environment**
   
   On Windows:
   ```bash
   .venv\Scripts\activate.bat
   ```
   
   On macOS/Linux:
   ```bash
   source .venv/bin/activate
   ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Configure environment variables**
   
   Create a `.env` file in the project root with the following variables:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   SLACK_BOT_TOKEN=your_slack_bot_token_here
   SLACK_CHANNEL_ID=your_slack_channel_id_here
   JIRA_SERVER=your_jira_server_url_here
   JIRA_USER=your_jira_username_here
   JIRA_API_TOKEN=your_jira_api_token_here
   ```

## Usage

### Running the Application

```bash
# Activate virtual environment first
.venv\Scripts\activate.bat

# Run the Streamlit app
python -m streamlit run app.py
```

The application will start at **http://localhost:8501**

### Using the Web Interface

1. **Upload Logs**:
   - Click "Upload ops log file (.log/.txt)" to select a file, or
   - Paste log content directly in the text area

2. **Analyze**:
   - Click the "Analyze" button to process the logs

3. **Review Results**:
   - **Incidents**: View detected incidents in JSON format
   - **Remediations**: See suggested fixes for each incident
   - **Cookbook**: Read the generated incident playbook
   - **Slack**: Check notification status
   - **JIRA Tickets**: View created ticket links

## Dependencies

Key libraries used in this project:

- **streamlit** (1.39.0): Web UI framework
- **langgraph** (0.2.50): Agent orchestration and state management
- **langchain** (0.3.7): LLM integration framework
- **langchain-openai** (0.2.8): OpenAI LLM support
- **pydantic** (2.9.2): Data validation
- **python-dotenv** (1.0.1): Environment variable management
- **slack-sdk** (3.33.1): Slack API integration
- **jira** (3.8.0): JIRA API integration

See [requirements.txt](requirements.txt) for the complete list.

## Configuration

### Environment Variables

Required environment variables for full functionality:

| Variable | Description | Example |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key for LLM access | `sk-...` |
| `SLACK_BOT_TOKEN` | Slack bot token for notifications | `xoxb-...` |
| `SLACK_CHANNEL_ID` | Slack channel ID for incidents | `C1234567` |
| `JIRA_SERVER` | JIRA server URL | `https://jira.example.com` |
| `JIRA_USER` | JIRA username | `user@example.com` |
| `JIRA_API_TOKEN` | JIRA API token | `ATATT1234...` |

### Streamlit Configuration

Modify `~/.streamlit/config.toml` for custom Streamlit settings (optional):

```toml
[logger]
level = "info"

[client]
showErrorDetails = true

[server]
port = 8501
```

## Troubleshooting

### Streamlit Not Found

If you get `'streamlit' is not recognized`, ensure:
1. Virtual environment is activated
2. Dependencies are installed: `pip install -r requirements.txt`
3. Use the full Python path: `.venv\Scripts\python.exe -m streamlit run app.py`

### Module Import Errors

If agents or orchestrator modules fail to import:
```bash
# Verify Python path
python -c "import sys; print(sys.path)"

# Reinstall packages
pip install -r requirements.txt --force-reinstall
```

### API Connection Errors

- Verify all `.env` variables are set correctly
- Check API credentials have appropriate permissions
- Ensure network connectivity to OpenAI, Slack, and JIRA

### Port Already in Use

If port 8501 is in use:
```bash
streamlit run app.py --server.port 8502
```

## Development

### Adding New Agents

1. Create a new file in `agents/` directory
2. Implement your agent function
3. Import and integrate in `graph/orchestrator.py`
4. Add corresponding UI output in `app.py`

### Extending the Workflow

Edit `graph/orchestrator.py` to:
- Add new nodes: `g.add_node("new_agent", n_new_agent)`
- Define edges: `g.add_edge("classify", "new_agent")`
- Update State TypedDict with new fields

## Support & Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| `.venv\Scripts\python.exe: No module named streamlit` | Reinstall: `pip install streamlit==1.39.0` |
| Import error for `langgraph` | Run `pip install -r requirements.txt` |
| Slack/JIRA connection fails | Verify API keys in `.env` file |
| Port 8501 already in use | Change port with `--server.port` flag |

### Performance Tips

- Process smaller log files first for faster analysis
- Use sample logs to test before production data
- Monitor LLM API usage to avoid quota limits

## License

[Specify your license here]

## Contributing

Contributions are welcome! Please follow these steps:
1. Fork the repository
2. Create a feature branch
3. Commit changes with clear messages
4. Submit a pull request

## Contact

For questions or issues, please contact [your contact info].

---

**Last Updated**: June 13, 2026
