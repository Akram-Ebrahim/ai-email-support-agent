import logging
from app.core.logging import setup_logging
from app.integrations.gmail.auth import google_auth
from app.integrations.gmail.client import get_client
from app.agent.graph import build_graph
from app.agent.context import AgentContext
from langchain_openai import ChatOpenAI
from app.core.config import get_settings

def main():

    # ==================================================
    #                    < SETUP >
    # ==================================================
    
    setup_logging()

    logger = logging.getLogger(__name__)
    logger.info("Starting email agent")

    settings = get_settings()

    # ==================================================
    #                  < GMAIL AUTH >
    # ==================================================
    
    creds = google_auth()

    gmail_client = get_client(
        creds=creds
    )

    # ==================================================
    #                     < LLM >
    # ==================================================
    
    llm = ChatOpenAI(
        model=settings.LLM_MODEL_NAME,
        temperature=0.3,
        api_key=settings.OPENAI_API_KEY,
        base_url=settings.OPENAI_API_BASE
    )

    # ==================================================
    #                  < JUDGE LLM >
    # ==================================================
    
    llm_judge = ChatOpenAI(
        model=settings.LLM_MODEL_NAME,
        temperature=0.0,
        api_key=settings.OPENAI_API_KEY,
        base_url=settings.OPENAI_API_BASE
    )

    # ==================================================
    #                  < AGENT CONTEXT >
    # ==================================================
    
    context = AgentContext(
        gmail_client=gmail_client,
        llm=llm,
        llm_judge=llm_judge,
        settings=settings
    )

    # ==================================================
    #                  < BUILD AGENT >
    # ==================================================
    
    agent = build_graph()
    
    # ==================================================
    #                  < INITIAL STATE >
    # ==================================================
    
    initial_state = {
        "message_id": "1a030597d49740ef",
        "thread_id": "",
        "rfc_message_id": "",
        "sender": "",
        "subject": "",
        "email_body": "",
        "intent": "",
        "context": "",
        "draft_reply": "",
        "reply_valid": False,
        "retry_count": 0,
        "error": "",
    }

    # ==================================================
    #                   < INVOKE >
    # ==================================================
    
    result = agent.invoke(
        initial_state,
        context=context,
    )

    # ==================================================
    #                    < RESULT >
    # ==================================================

    if result["error"]:
        logger.error(
            "Agent failed: %s",
            result["error"]
        )

    logger.info("Agent finished")

    print("\nAgent Result:")
    print("-" * 60)
    print(result)

if __name__ == "__main__":
    main()