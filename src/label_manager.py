# src/label_manager.py

from typing import Optional


def get_label_id(service, label_name: str) -> Optional[str]:
    """
    Return Gmail label ID if label exists, otherwise None.
    """
    labels_response = service.users().labels().list(userId="me").execute()
    labels = labels_response.get("labels", [])

    for label in labels:
        if label.get("name") == label_name:
            return label.get("id")

    return None


def create_label(service, label_name: str) -> str:
    """
    Create a Gmail label and return its ID.
    """
    label_body = {
        "name": label_name,
        "labelListVisibility": "labelShow",
        "messageListVisibility": "show",
    }

    created_label = (
        service.users()
        .labels()
        .create(userId="me", body=label_body)
        .execute()
    )

    return created_label["id"]


def get_or_create_label(service, label_name: str) -> str:
    """
    Return existing label ID or create it if missing.
    """
    label_id = get_label_id(service, label_name)

    if label_id:
        return label_id

    return create_label(service, label_name)


def apply_label(service, message_id: str, label_id: str):
    """
    Apply a Gmail label to a message.
    """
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


def remove_label(service, message_id: str, label_id: str):
    """
    Remove a Gmail label from a message.
    Optional helper for later.
    """
    body = {
        "addLabelIds": [],
        "removeLabelIds": [label_id],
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