from app.integrations.gmail.sync import GmailSyncStore

def test_history_id_storage(tmp_path):

    db_path = tmp_path / "gmail_sync.db"

    store = GmailSyncStore(
        db_path=str(db_path)
    )

    assert store.get_history_id() is None

    store.save_history_id("123")

    assert store.get_history_id() == "123"

    store.save_history_id("456")

    assert store.get_history_id() == "456"