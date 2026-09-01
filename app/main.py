import logging
from app.core.logging import setup_logging
from app.integrations.gmail.auth import google_auth
from app.integrations.gmail.client import get_client
from app.agent.graph import build_graph
from app.agent.context import AgentContext
from langchain_openai import ChatOpenAI
from app.core.config import get_settings
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command
from app.services.rag.retriever import Retriever
from app.integrations.gmail.reader import get_messages
from app.services.memory.service import MemoryService
from app.db.session import SessionLocal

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
    #               < GMAIL Messages >
    # ==================================================

    messages = get_messages(gmail_client)

    if not messages:
        logger.warning("No messages found in inbox")
        return

    last_message_id = messages[0]["id"]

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
    #                < DATABASE SESSION >
    # ==================================================
    db = SessionLocal()

    # ==================================================
    #                 < AGENT CONTEXT >
    # ==================================================
    
    context = AgentContext(
        gmail_client=gmail_client,
        llm=llm,
        llm_judge=llm_judge,
        settings=settings,
        retriever=Retriever(),
        memory_service=MemoryService(db)
    )

    # Set Checkpointer
    checkpointer = InMemorySaver()

    # ==================================================
    #                  < BUILD AGENT >
    # ==================================================
    
    agent = build_graph(checkpointer)
    
    # ==================================================
    #                  < INITIAL STATE >
    # ==================================================
    
    initial_state = {
        "message_id": last_message_id,
        "thread_id": "",
        "rfc_message_id": "",
        "sender": "",
        "subject": "",
        "email_body": "",
        "intent": "",
        "context": "",
        "draft_reply": "",
        "reply_valid": False,
        "approved": False,
        "retry_count": 0,
        "error": "",
        "memory": ""
    }

    # ==================================================
    #                < Agent Config >
    # ==================================================
    config = {
        "configurable": {
            "thread_id": "email-123" # Agent Thread Id
        }
    }

    # ==================================================
    #                   < INVOKE >
    # ==================================================
    
    result = agent.invoke(
        initial_state,
        config=config,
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

    # ==================================================
    #                    < RESUME >
    # ==================================================
    interrupts = result.get("__interrupt__", [])

    if interrupts:
        interrupt_data = interrupts[0].value

        interrupt_msg = "\n".join([
            f"\nAgent interrupted due to: {interrupt_data['type']}",
            f"To: {interrupt_data['to']}",
            f"Subject: {interrupt_data['subject']}",
            f"Draft:\n{interrupt_data['draft']}",
            f"\n{interrupt_data['message']} (T/F)",
        ])


    while True:
        user_input = input(interrupt_msg + "\n> ").strip().upper()

        if user_input == "T":
            user_input = True
            break

        if user_input == "F":
            user_input = False
            break

        print("\nPlease enter T or F.\n")

    # ==================================================
    #                  < FINAL RESULT >
    # ==================================================
    final_result = agent.invoke(
        Command(resume=user_input),
        config=config,
        context=context
    )

    db.close()

    print("\nAgent Final Result:")
    print("-" * 60)
    print(final_result)


if __name__ == "__main__":
    main()