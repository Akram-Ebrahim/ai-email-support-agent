from googleapiclient.errors import HttpError
import logging
import base64

logger = logging.getLogger(__name__)


def get_messages(gmail_client, max_results: int = 5):
    """
    Get messages from the Gmail inbox.
    """

    try:
        
        results = gmail_client.users().messages().list(
            userId="me",
            maxResults=max_results,
            labelIds=["INBOX"]
        ).execute()

        messages = results.get("messages", [])

        logger.info(
            "Messages found: %d",
            len(messages),
        )

        return messages
    
    except HttpError:
        logger.exception("Failed to retrieve Gmail messages")
        raise


def get_message(gmail_client, message_id: str):
    """
    Get message from the Gmail by message_id.
    """
    
    try:
        msg = gmail_client.users().messages().get(
            userId="me",
            id=message_id
        ).execute()

        logger.info("Message Retrieved successfully: %s", message_id)

        return msg

    except HttpError:
        logger.exception("Failed to retrieve Gmail message: %s", message_id)
        raise


def parse_message(message: dict) -> dict:
    """
    Parse a raw Gmail message into a clean structure.
    """
    
    headers = message.get("payload", {}).get("headers", [])

    sender = ""
    subject = ""
    rfc_message_id = ""

    for header in headers:
        
        name = header.get("name", "").lower()
        value = header.get("value", "")

        if name == "from":
            sender = value
        
        elif name == "subject":
            subject = value

        elif name == "message-id":
            rfc_message_id = value

    body = _extract_body(
        message.get("payload", {})
    )

    parsed_message = {
        "message_id": message.get("id", ""),
        "thread_id": message.get("threadId", ""),
        "rfc_message_id": rfc_message_id,
        "sender": sender,
        "subject": subject,
        "body": body,
    }

    logger.info(
        "Message parsed successfully: %s",
        message.get("id", ""),
    )

    return parsed_message


def get_history(gmail_client, start_history_id: str):

    return gmail_client.users().history().list(
        userId="me",
        startHistoryId=start_history_id,
        historyTypes=["messageAdded"],
    ).execute()


def get_added_message_ids(
    history: dict,
) -> list[str]:

    message_ids = []

    for record in history.get("history", []):

        for item in record.get("messagesAdded", []):

            message = item.get("message", {})

            message_id = message.get("id")

            if message_id:
                message_ids.append(message_id)

    return message_ids


def _extract_body(payload: dict) -> str:
    """
    Extract plain text body from Gmail message payload.
    """

    mime_type = payload.get("mimeType", "")

    # Simple message
    if mime_type == "text/plain":
        
        data = payload.get("body", {}).get("data")

        if data:
            return base64.urlsafe_b64decode(data).decode(
                "utf-8",
                errors="replace",
            )
    
    # Multipart message
    parts = payload.get("parts", [])

    for part in parts:

        body = _extract_body(part)

        if body:
            return body
        
    return ""