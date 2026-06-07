import os.path
from typing import List, Dict, Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


SCOPES = ["https://www.googleapis.com/auth/gmail.modify"]


def get_gmail_service():
    creds = None

    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists("credentials.json"):
                raise FileNotFoundError(
                    "Missing credentials.json. Download it from Google Cloud Console "
                    "and place it in the repo root."
                )

            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json",
                SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open("token.json", "w") as token:
            token.write(creds.to_json())

    return build("gmail", "v1", credentials=creds)


def list_unread_messages(service, max_results: int = 5) -> List[Dict]:
    result = (
        service.users()
        .messages()
        .list(
            userId="me",
            labelIds=["INBOX"],
            q="is:unread -label:AI/Processed",
            maxResults=max_results,
        )
        .execute()
    )

    return result.get("messages", [])


def get_message(service, message_id: str) -> Dict:
    return (
        service.users()
        .messages()
        .get(
            userId="me",
            id=message_id,
            format="full",
        )
        .execute()
    )


def get_or_create_label(service, label_name: str) -> str:
    labels = service.users().labels().list(userId="me").execute().get("labels", [])

    for label in labels:
        if label["name"] == label_name:
            return label["id"]

    label_body = {
        "name": label_name,
        "labelListVisibility": "labelShow",
        "messageListVisibility": "show",
    }

    created = (
        service.users()
        .labels()
        .create(userId="me", body=label_body)
        .execute()
    )

    return created["id"]


def apply_label(service, message_id: str, label_id: str):
    body = {
        "addLabelIds": [label_id],
        "removeLabelIds": [],
    }

    return (
        service.users()
        .messages()
        .modify(
            userId="me",
            id=message_id,
            body=body,
        )
        .execute()
    )