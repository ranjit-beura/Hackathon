import os
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

def notify_slack(summary: str, cookbook: str) -> str:
    token = os.getenv("SLACK_BOT_TOKEN")
    channel = os.getenv("SLACK_CHANNEL", "#incidents")
    if not token:
        return "Slack skipped (no token)."
    client = WebClient(token=token)
    try:
        text = f"*🚨 Incident Report*\n{summary}\n\n*Cookbook (excerpt):*\n{cookbook[:2500]}"
        resp = client.chat_postMessage(channel=channel, text=text, mrkdwn=True)
        return f"Posted to Slack (ts={resp['ts']})"
    except SlackApiError as e:
        return f"Slack error: {e.response['error']}"