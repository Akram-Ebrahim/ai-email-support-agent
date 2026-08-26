def start_watch(gmail_client, topic_name: str):

    return gmail_client.users().watch(
        userId="me",
        body={
            "topicName": topic_name,
            "labelIds": ["INBOX"],
        }
    ).execute()