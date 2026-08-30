import os
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
import logging
from google.auth.exceptions import RefreshError

logger = logging.getLogger(__name__)

SCOPES = [
  "https://www.googleapis.com/auth/gmail.readonly",
  "https://www.googleapis.com/auth/gmail.send"
]

def google_auth() -> Credentials:

    creds = None

    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file(
            "token.json",
		  	SCOPES
        )

    # If credentials are missing or invalid
    if not creds or not creds.valid:

        # Refresh expired credentials
        if creds and creds.expired and creds.refresh_token:

            try:
                creds.refresh(Request())

            except RefreshError:
                logger.warning(
                    "Gmail token expired or revoked. "
                    "Starting OAuth flow again."
                )

                flow = InstalledAppFlow.from_client_secrets_file(
                    "credentials.json",
                    SCOPES
                )

                creds = flow.run_local_server(
                    port=0,
                    open_browser=False
                )


        # Run OAuth flow
        else:
            
            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json",
                SCOPES
            )
            
            creds = flow.run_local_server(
                port=0,
                open_browser=False
            )
            
        # Save credentials for future runs
        with open("token.json", "w") as token:
            token.write(creds.to_json())

    logger.info("Gmail authentication ready!")

    return creds