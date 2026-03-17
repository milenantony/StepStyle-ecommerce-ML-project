import requests
from django.conf import settings


def send_slack_block(blocks):

    url = settings.SLACK_WEBHOOK_URL

    payload = {
        "blocks": blocks
    }

    try:
        response = requests.post(url, json=payload)
        print("Slack:", response.status_code)
    except Exception as e:
        print("Slack Error:", e)

# ==============================
# 🛒 ORDER PLACED ALERT
# ==============================
def slack_order_placed(user, total):
    blocks = [
        {
            "type": "header",
            "text": {"type": "plain_text", "text": "🛒 New Order Placed"}
        },
        {"type": "divider"},
        {
            "type": "section",
            "fields": [
                {"type": "mrkdwn", "text": f"*User:*\n{user.name}"},
                {"type": "mrkdwn", "text": f"*Email:*\n{user.email}"}
            ]
        },
        {
            "type": "section",
            "fields": [
                {"type": "mrkdwn", "text": f"*Total:*\n₹ {total}"},
                {"type": "mrkdwn", "text": "*Status:*\nProcessing"}
            ]
        },
        {"type": "divider"},
        {
            "type": "context",
            "elements": [
                {"type": "mrkdwn", "text": "StepStyle Ecommerce System"}
            ]
        }
    ]
    send_slack_block(blocks)


# ==============================
# 🚚 ORDER DELIVERED ALERT
# ==============================
def slack_order_delivered(user):
    blocks = [
        {
            "type": "header",
            "text": {"type": "plain_text", "text": "🚚 Order Delivered"}
        },
        {"type": "divider"},
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"🎉 Order delivered successfully for *{user.name}*"
            }
        },
        {"type": "divider"},
        {
            "type": "context",
            "elements": [
                {"type": "mrkdwn", "text": "StepStyle Logistics"}
            ]
        }
    ]
    send_slack_block(blocks)


# ==============================
# 🚨 SQL ALERT
# ==============================
def slack_sql_alert(user, ip):
    blocks = [
        {
            "type": "header",
            "text": {"type": "plain_text", "text": "🚨 SECURITY ALERT"}
        },
        {"type": "divider"},
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": "*SQL Injection Attempt Detected*"
            }
        },
        {
            "type": "section",
            "fields": [
                {"type": "mrkdwn", "text": f"*User:*\n{user.name}"},
                {"type": "mrkdwn", "text": f"*IP Address:*\n{ip}"}
            ]
        },
        {
            "type": "section",
            "fields": [
                {"type": "mrkdwn", "text": "*Risk Level:*\nHIGH"},
                {"type": "mrkdwn", "text": "*Action:*\nBlocked"}
            ]
        },
        {"type": "divider"},
        {
            "type": "context",
            "elements": [
                {"type": "mrkdwn", "text": "StepStyle Security System"}
            ]
        }
    ]
    send_slack_block(blocks)