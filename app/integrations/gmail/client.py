from google.auth.credentials import Credentials
from googleapiclient.discovery import build
import logging

logger = logging.getLogger(__name__)

def get_client(creds: Credentials):
    
    gmail = build(
        "gmail",
        "v1",
        credentials=creds
    )

    logger.info("Gmail service ready!")

    return gmail