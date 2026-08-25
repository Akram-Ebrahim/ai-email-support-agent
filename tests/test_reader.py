from app.integrations.gmail.reader import get_added_message_ids

def test_get_added_message_ids():

    history = {
        "history": [
            {
                "id": "100",
                "messagesAdded": [
                    {
                        "message": {
                            "id": "msg-1",
                            "threadId": "thread-1",
                        }
                    },
                    {
                        "message": {
                            "id": "msg-2",
                            "threadId": "thread-2",
                        }
                    },
                ]
            }
        ]
    }

    result = get_added_message_ids(history)

    assert result == [
        "msg-1",
        "msg-2",
    ]

    result = get_added_message_ids({})

    assert result == []