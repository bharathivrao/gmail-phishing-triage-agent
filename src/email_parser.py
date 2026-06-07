import base64
import re
from typing import Dict, List
from bs4 import BeautifulSoup


URL_PATTERN = re.compile(r"https?://[^\s<>\"]+")


def get_header(headers: List[Dict], name: str) -> str:
    for header in headers:
        if header.get("name", "").lower() == name.lower():
            return header.get("value", "")
    return ""


def decode_body(data: str) -> str:
    if not data:
        return ""

    try:
        decoded = base64.urlsafe_b64decode(data.encode("UTF-8")).decode(
            "utf-8",
            errors="ignore",
        )
        return decoded
    except Exception:
        return ""


def extract_body(payload: Dict) -> str:
    body_data = payload.get("body", {}).get("data")

    if body_data:
        return decode_body(body_data)

    parts = payload.get("parts", [])

    text_chunks = []

    for part in parts:
        mime_type = part.get("mimeType", "")
        part_body = part.get("body", {}).get("data")

        if part_body and mime_type in ["text/plain", "text/html"]:
            text_chunks.append(decode_body(part_body))

        if "parts" in part:
            nested_text = extract_body(part)
            if nested_text:
                text_chunks.append(nested_text)

    return "\n".join(text_chunks)


def clean_text(text: str) -> str:
    soup = BeautifulSoup(text, "html.parser")
    plain_text = soup.get_text(separator=" ")
    plain_text = re.sub(r"\s+", " ", plain_text).strip()
    return plain_text


def extract_urls(text: str) -> List[str]:
    return list(set(URL_PATTERN.findall(text)))


def parse_gmail_message(message: Dict) -> Dict:
    payload = message.get("payload", {})
    headers = payload.get("headers", [])

    raw_body = extract_body(payload)
    body = clean_text(raw_body)
    urls = extract_urls(body)

    return {
        "id": message.get("id"),
        "thread_id": message.get("threadId"),
        "from": get_header(headers, "From"),
        "reply_to": get_header(headers, "Reply-To"),
        "to": get_header(headers, "To"),
        "subject": get_header(headers, "Subject"),
        "date": get_header(headers, "Date"),
        "snippet": message.get("snippet", ""),
        "body": body[:4000],
        "urls": urls[:20],
    }