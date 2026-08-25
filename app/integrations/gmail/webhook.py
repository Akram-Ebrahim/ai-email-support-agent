import base64
import json

def decode_notification(data: str) -> dict:

    decoded_data = base64.urlsafe_b64decode(
        data + "=" * (-len(data) % 4)
    )

    return json.loads(
        decoded_data.decode("utf-8")
    )