import json
import requests
from typing import Dict

from src.config import OLLAMA_BASE_URL, OLLAMA_MODEL


CLASSIFICATION_SCHEMA = {
    "type": "object",
    "properties": {
        "classification": {
            "type": "string",
            "enum": ["SAFE", "SPAM", "PHISHING", "REVIEW"],
        },
        "risk_score": {
            "type": "integer",
            "minimum": 0,
            "maximum": 100,
        },
        "reasons": {
            "type": "array",
            "items": {"type": "string"},
        },
        "recommended_action": {
            "type": "string",
        },
    },
    "required": [
        "classification",
        "risk_score",
        "reasons",
        "recommended_action",
    ],
}


def build_prompt(email: Dict) -> str:
    return f"""
You are an email security classifier.

Classify the Gmail message as one of:
SAFE, SPAM, PHISHING, REVIEW.

Return JSON only.

Rules:
- PHISHING: credential theft, fake login, payment fraud, impersonation, malicious links, OTP/password request.
- SPAM: marketing, bulk unsolicited, low-risk unwanted message.
- REVIEW: suspicious but not enough evidence.
- SAFE: normal personal, business, or transactional email.

Be conservative. If unsure, choose REVIEW.

Email:
From: {email.get("from")}
Reply-To: {email.get("reply_to")}
To: {email.get("to")}
Date: {email.get("date")}
Subject: {email.get("subject")}
Snippet: {email.get("snippet")}
URLs: {email.get("urls")}

Body:
{email.get("body")}
"""


def classify_email(email: Dict) -> Dict:
    response = requests.post(
        f"{OLLAMA_BASE_URL}/api/chat",
        json={
            "model": OLLAMA_MODEL,
            "stream": False,
            "format": CLASSIFICATION_SCHEMA,
            "messages": [
                {
                    "role": "user",
                    "content": build_prompt(email),
                }
            ],
        },
        timeout=90,
    )

    response.raise_for_status()

    content = response.json()["message"]["content"]

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {
            "classification": "REVIEW",
            "risk_score": 50,
            "reasons": [
                "Model did not return valid JSON.",
                content[:300],
            ],
            "recommended_action": "Review manually.",
        }