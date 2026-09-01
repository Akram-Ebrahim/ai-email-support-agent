from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command
from app.core.config import get_settings
from app.integrations.gmail.auth import google_auth
from app.integrations.gmail.client import get_client
from app.agent.context import AgentContext
from app.agent.graph import build_graph
from app.core.config import Settings
from app.integrations.gmail.reader import (
    get_history, 
    get_added_message_ids
)
from app.integrations.gmail.sync import GmailSyncStore
from app.integrations.gmail.watcher import start_watch
from app.services.rag.retriever import Retriever
from app.services.memory.service import MemoryService
from app.db.session import get_db

class AgentService:

    def __init__(self, settings: Settings):

        # Gmail
        creds = google_auth()

        gmail_client = get_client(
            creds=creds
        )

        # LLM
        llm = ChatOpenAI(
            model=settings.LLM_MODEL_NAME,
            temperature=0.3,
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_API_BASE
        )

        # Judge LLM
        llm_judge = ChatOpenAI(
            model=settings.LLM_MODEL_NAME,
            temperature=0.0,
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_API_BASE,
        )

        # Database Session
        db = get_db()

        # Agent Context
        self.context = AgentContext(
            gmail_client=gmail_client,
            llm=llm,
            llm_judge=llm_judge,
            settings=settings,
            retriever=Retriever(),
            memory_service=MemoryService(db)
        )

        # Checkpointer
        checkpointer = InMemorySaver()

        # Graph
        self.agent = build_graph(
            checkpointer=checkpointer
        )

        # Gmail Store
        self.sync_store = GmailSyncStore()

    def run(self, message_id: str):

        graph_thread_id = f"email-{message_id}"

        initial_state = {
            "message_id": message_id,
            "thread_id": "",
            "rfc_message_id": "",
            "sender": "",
            "customer_name": "",
            "subject": "",
            "body": "",
            "intent": "",
            "context": "",
            "draft_reply": "",
            "reply_valid": False,
            "approved": False,
            "retry_count": 0,
            "error": "",
            "message": ""
        }

        config = self._get_config(
            thread_id=graph_thread_id
        )

        result = self.agent.invoke(
            initial_state,
            config=config,
            context=self.context
        )

        result["graph_thread_id"] = graph_thread_id

        return result
        

    def resume(self, thread_id: str, approved: bool):

        config = self._get_config(
            thread_id=thread_id
        )

        return self.agent.invoke(
            Command(resume=approved),
            config=config,
            context=self.context,
        )

    def handle_gmail_notification(self, history_id: str):

        last_history_id = self.sync_store.get_history_id()

        if last_history_id is None:

            self.sync_store.save_history_id(
                history_id
            )

            return []

        history = get_history(
            self.context.gmail_client,
            start_history_id=last_history_id,
        )

        message_ids = get_added_message_ids(
            history
        )

        results = []

        for message_id in message_ids:

            result = self.run(
                message_id
            )

            results.append(result)

        self.sync_store.save_history_id(
            history_id
        )

        return results

    def start_gmail_watch(self):

        return start_watch(
            self.context.gmail_client,
            topic_name=self.context.settings.GMAIL_PUBSUB_TOPIC
        )


    def _get_config(self, thread_id: str):

        return {
            "configurable": {
                "thread_id": thread_id
            }
        }