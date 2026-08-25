from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command
from app.core.config import get_settings
from app.integrations.gmail.auth import google_auth
from app.integrations.gmail.client import get_client
from app.agent.context import AgentContext
from app.agent.graph import build_graph
from app.core.config import Settings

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

        # Agent Context
        self.context = AgentContext(
            gmail_client=gmail_client,
            llm=llm,
            llm_judge=llm_judge,
            settings=settings,
        )

        # Checkpointer
        checkpointer = InMemorySaver()

        # Graph
        self.agent = build_graph(
            checkpointer=checkpointer
        )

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


    def _get_config(self, thread_id: str):

        return {
            "configurable": {
                "thread_id": thread_id
            }
        }