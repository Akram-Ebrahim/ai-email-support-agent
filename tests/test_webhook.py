import base64
import json
from app.integrations.gmail.webhook import decode_notification

def test_decode_notification():

    notification = {
        "emailAddress": "test@gmail.com",
        "historyId": "12345",
    }

    encoded = base64.urlsafe_b64encode(
        json.dumps(notification).encode()
    ).decode()

    result = decode_notification(encoded)

    assert result == notification