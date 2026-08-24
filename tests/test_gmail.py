import logging
from app.core.logging import setup_logging
from app.integrations.gmail.auth import google_auth
from app.integrations.gmail.client import get_client
from app.integrations.gmail.reader import (
    get_messages,
    get_message,
    parse_message,
)
from app.integrations.gmail.sender import send_reply

setup_logging()

logger = logging.getLogger(__name__)

def main():

    # -------------------------
    # 1. Authentication
    # -------------------------

    logger.info("Starting Gmail test")

    creds = google_auth()

    # -------------------------
    # 2. Gmail Client
    # -------------------------

    gmail = get_client(creds)

    # -------------------------
    # 3. Read messages
    # -------------------------

    messages = get_messages(
        gmail,
        max_results=5,
    )

    if not messages:
        logger.warning("No messages found in inbox")
        return
    
    print("\nMessages:")
    print("-" * 50)

    for index, msg in enumerate(messages, start=1):
        print(
            f"{index}. "
            f"message_id={msg['id']}"
        )

    # -------------------------
    # 4. Get first message
    # -------------------------

    message_id = messages[0]["id"]

    raw_message = get_message(
        gmail,
        message_id,
    )

    # -------------------------
    # 5. Parse message
    # -------------------------

    email = parse_message(
        raw_message
    )

    print("\nSelected Email:")
    print("-" * 50)

    print("Message ID:")
    print(email["message_id"])

    print("\nThread ID:")
    print(email["thread_id"])

    print("\nRFC Message ID:")
    print(email["rfc_message_id"])

    print("\nFrom:")
    print(email["sender"])

    print("\nSubject:")
    print(email["subject"])

    print("\nBody:")
    print(email["body"])

    # -------------------------
    # 6. ASK BEFORE SENDING
    # -------------------------

    print("\n" + "=" * 50)

    answer = input(
        "Send a test reply to this email? (yes/no): "
    )

    if answer.lower() != "yes":
        print("Test finished without sending.")
        return
    
    # -------------------------
    # 7. Send Reply
    # -------------------------

    sent = send_reply(
        gmail_client=gmail,
        to=email["sender"],
        subject=f"[TEST] Re: {email['subject']}",
        body=(
            "Hello,\n\n"
            "This is a test email sent as part of the Gmail integration test "
            "for my AI email agent.\n\n"
            "No action is required.\n\n"
            "Best regards,\n"
            "Akram"
        ),
        thread_id=email["thread_id"],
        rfc_message_id=email["rfc_message_id"],
    )

    print("\nReply sent successfully!")
    print("Sent message ID:", sent.get("id"))

if __name__ == "__main__":
    main()