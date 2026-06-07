from src.config import MAX_EMAILS, DRY_RUN
from src.gmail_client import (
    get_gmail_service,
    list_unread_messages,
    get_message,
    get_or_create_label,
    apply_label,
)
from src.email_parser import parse_gmail_message
from src.ollama_classifier import classify_email
from src.label_manager import (
    get_or_create_label,
    apply_label,
)

LABEL_MAP = {
    "SAFE": "AI/Safe",
    "SPAM": "AI/Spam",
    "PHISHING": "AI/Phishing Suspected",
    "REVIEW": "AI/Review",
}


def main():
    print("Starting Gmail phishing triage agent...")
    print(f"DRY_RUN={DRY_RUN}")

    service = get_gmail_service()
    messages = list_unread_messages(service, max_results=MAX_EMAILS)

    if not messages:
        print("No unread inbox messages found.")
        return

    print(f"Found {len(messages)} unread messages.")

    for item in messages:
        message_id = item["id"]

        raw_message = get_message(service, message_id)
        email = parse_gmail_message(raw_message)

        print("\n" + "=" * 80)
        print(f"From: {email['from']}")
        print(f"Subject: {email['subject']}")

        result = classify_email(email)

        classification = result.get("classification", "REVIEW")
        risk_score = result.get("risk_score", 50)
        reasons = result.get("reasons", [])

        print(f"Classification: {classification}")
        print(f"Risk score: {risk_score}")
        print(f"Reasons: {reasons}")

        label_name = LABEL_MAP.get(classification, "AI/Review")

        if DRY_RUN:
            print(f"DRY RUN: Would apply label: {label_name}")
            print("DRY RUN: Would apply label: AI/Processed")
        else:
            label_id = get_or_create_label(service, label_name)
            apply_label(service, message_id, label_id)

            processed_label_id = get_or_create_label(service, "AI/Processed")
            apply_label(service, message_id, processed_label_id)

            print(f"Applied label: {label_name}")
            print("Applied label: AI/Processed")


if __name__ == "__main__":
    main()