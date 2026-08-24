from email.mime.text import MIMEText
from googleapiclient.errors import HttpError
import base64
import logging

logger = logging.getLogger(__name__)


def send_reply(gmail_client, to: str, subject: str, body: str, thread_id: str = None, rfc_message_id: str = None,) -> dict:
    """
    Send a reply to an existing Gmail message.
    """

    try:

        message = MIMEText(
            body,
            "plain",
            "utf-8"
        )

        message["To"] = to
        message["Subject"] = subject

        # Email Reply
        if rfc_message_id:
            message["In-Reply-To"] = rfc_message_id
            message["References"] = rfc_message_id

        raw_message = base64.urlsafe_b64encode(
            message.as_bytes()
        ).decode()

        body_data = {
            "raw": raw_message
        }

        if thread_id:
            body_data["threadId"] = thread_id

        sent = (
            gmail_client
            .users()
            .messages()
            .send(
                userId="me",
                body=body_data
            )
            .execute()
        )

        logger.info(
            "Reply sent successfully: %s",
            sent.get("id"),
        )

        return sent

    except HttpError:
        logger.exception(
            "Failed to send Gmail reply"
        )
        raise