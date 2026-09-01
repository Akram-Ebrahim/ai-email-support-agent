import re
from langgraph.runtime import Runtime
from langgraph.types import interrupt
from app.agent.state import EmailState
from app.agent.context import AgentContext
from app.integrations.gmail.reader import get_message, parse_message
from app.integrations.gmail.sender import send_reply
from email.utils import parseaddr
from app.services.memory.prompts import EXTRACT_MEMORY_PROMPT
from app.services.memory.schemas import MemoryExtraction

# ================================================== #
#                   < READ EMAIL > 
# ================================================== #
def read_email_node(state: EmailState, runtime: Runtime[AgentContext]):

    gmail_client = runtime.context.gmail_client

    email = get_message(
        gmail_client,
        state["message_id"]
    )

    parsed_email = parse_message(email)

    sender_name, _ = parseaddr(
        parsed_email["sender"]
    )

    return {
        "thread_id": parsed_email["thread_id"],
        "rfc_message_id": parsed_email["rfc_message_id"],
        "sender": parsed_email["sender"],
        "customer_name": sender_name,
        "subject": parsed_email["subject"],
        "body": parsed_email["body"],
        "error": ""
    }

# ================================================== #
#                 < CLASSIFY EMAIL >
# ================================================== #
def classify_email_node(state: EmailState, runtime: Runtime[AgentContext]):

    llm = runtime.context.llm

    prompt = f"""
    You are an email support classifier.

    Classify the email into exactly ONE category:

    FAQ
    ORDER
    GENERAL

    Email subject:
    {state["subject"]}

    Email body:
    {state["body"]}

    Return ONLY the category.
    """

    result = llm.invoke(prompt)

    intent = result.content.strip().upper()

    if intent not in ["FAQ", "ORDER", "GENERAL"]:
        intent = "GENERAL"

    return {
        "intent": intent
    }

# ================================================== #
#                  < EMAIL ROUTER >
# ================================================== #
def route_email_node(state: EmailState):

    if state["intent"] == "FAQ":
        return "faq"

    if state["intent"] == "ORDER":
        return "order"

    return "general"

# ================================================== #
#                      < FAQ >
# ================================================== #
def faq_node(state: EmailState, runtime: Runtime[AgentContext]):

    retriever = runtime.context.retriever

    query = (
        state["subject"]
        + "\n"
        + state["body"]
    )

    retrieved_chunks = retriever.retrieve(
        query=query,
        top_k=5
    )

    context_parts = []
    for chunk in retrieved_chunks:

        content = chunk.get("content")
        metadata = chunk.get("metadata")

        if not content:
            continue

        context_parts.append(
            "\n".join([
                f"Question: {metadata.get("User Question", "")}"
                f"FAQ Category: {metadata.get("FAQ Category", "")}",
                f"Answer: {content}",
            ])
        )

    context = "\n\n---\n\n".join(context_parts)

    return {
        "context": context
    }

# ================================================== #
#                     < ORDERS >
# ================================================== #
ORDERS = {
    "1001": {
        "status": "shipped",
        "estimated_delivery": "August 25"
    },
    "1002": {
        "status": "processing",
        "estimated_delivery": "August 27"
    }
}

def order_node(state: EmailState):

    email_text = (
        state["subject"]
        + "\n"
        + state["body"]
    )

    match = re.search(
        r"\b\d{4,}\b",
        email_text
    )

    if not match:
        return {
            "context": "\n".join([
                "We could not identify an order number.",
                "Ask the customer to provide their order number."
            ])
        }

    order_id = match.group()

    order = ORDERS.get(order_id)

    if not order:
        return {
            "context": f"""
            Order {order_id} was not found.
            Ask the customer to verify the order number.
            """
        }

    return {
        "context": f"""
        Order number: {order_id}
        Status: {order["status"]}
        Estimated delivery: {order["estimated_delivery"]}
        """
    }
# ================================================== #
#                    < GENERAL >
# ================================================== #
def general_node(state: EmailState):

    return {
        "context": """
        This is a general customer support email.
        Answer politely and honestly.
        Do not invent company policies.
        """
    }

# ================================================== #
#                  < LOAD MEMORY >
# ================================================== #
def load_memory_node(state: EmailState, runtime: Runtime[AgentContext]):

    memory_service = runtime.context.memory_service

    _, customer_email = parseaddr(
        state["sender"]
    )

    interactions = memory_service.get_recent_interactions(
        customer_email=customer_email
    )

    memory = memory_service.format_for_llm(
        interactions=interactions
    )

    return {
        "memory": memory
    }

# ================================================== #
#                 < GENERATE REPLY >
# ================================================== #
def generate_reply_node(state: EmailState, runtime: Runtime[AgentContext]):

    settings = runtime.context.settings

    llm = runtime.context.llm
    
    prompt = f"""
    You are a customer support email agent.

    # Customer memory:
    {state.get("memory", "No previous interactions found.")}

    # Current email:

    ## Customer name:
    {state["customer_name"]}

    ## Subject:
    {state["subject"]}

    ## Body:
    {state["body"]}

    ## Relevant information:
    {state["context"]}

    Generate a professional and helpful reply.

    Rules:
    - Use customer memory only when relevant.
    - Do not invent facts.
    - Prefer the current email and retrieved context over old memory.
    - Do NOT answer questions as if you are the customer.
    - Do NOT pretend to be the customer.
    - Use the customer's name when available.
    - Never use placeholders such as [Customer Name].
    - Do not include a subject line.
    - Return only the email body.

    Signature:
    You MUST end the email with exactly:

    Best regards,
    {settings.AGENT_NAME}
    {settings.AGENT_ROLE}
    """

    result = llm.invoke(prompt)

    return {
        "draft_reply": result.content.strip()
    }

# ================================================== #
#                < VALIDATE REPLY >
# ================================================== #
def validate_reply_node(state: EmailState, runtime: Runtime[AgentContext]):

    llm_judge = runtime.context.llm_judge

    prompt = f"""
    Check whether the following reply is fully supported
    by the provided information.

    Information:
    {state["context"]}

    Reply:
    {state["draft_reply"]}

    Return ONLY:
    YES
    or
    NO
    """

    result = llm_judge.invoke(prompt)

    valid = (
        result.content.strip().upper() == "YES"
    )

    return {
        "reply_valid": valid,
        "retry_count": ( 
            state["retry_count"] + 1
            if not valid 
            else state["retry_count"]
        )
    }

# ================================================== #
#                < VALIDATION ROUTER >
# ================================================== #
def route_after_validation(state: EmailState):

    if state["reply_valid"]:
        return "approve"
    
    if state["retry_count"] >= 2:
        return "error"

    return "regenerate"

# ================================================== #
#                  < HUMAN APPROVAL >
# ================================================== #
def approval_node(state: EmailState):

    approved = interrupt({
        "type": "email_approval",
        "message": "Do you want to send this email?",
        "to": state["sender"],
        "subject": state["subject"],
        "draft": state['draft_reply']
    })

    return {
        "approved": approved
    }

# ================================================== #
#                 < APPROVAL ROUTER >
# ================================================== #
def route_after_approve(state: EmailState):

    if state["approved"]:
        return "send"

    else:
        return "end"

# ================================================== #
#                      < ERROR >
# ================================================== #
def error_node(state: EmailState):

    return {
        "error": "Failed to generate a valid reply after maximum retries."
    }

# ================================================== #
#                   < SEND REPLY >
# ================================================== #
def send_email_node(state: EmailState, runtime: Runtime[AgentContext]):
    
    gmail_client = runtime.context.gmail_client

    sender = state["sender"]

    # sender might look like:
    # John Doe <john@example.com>
    match = re.search(
        r"<([^>]+)>",
        sender
    )

    if match:
        to_email = match.group(1)
    else:
        to_email = sender.strip()

    reply_subject = state["subject"]

    if not reply_subject.lower().startswith("re:"):
        reply_subject = "Re: " + reply_subject

    send_reply(
        gmail_client=gmail_client,
        to=to_email,
        subject=reply_subject,
        body=state["draft_reply"],
        thread_id=state["thread_id"],
        rfc_message_id=state["rfc_message_id"]
    )

    return {}

# ================================================== #
#                 < EXTRACT MEMORY >
# ================================================== #
def extract_memory_node(state: EmailState, runtime: Runtime[AgentContext]):

    memory_service = runtime.context.memory_service

    llm = runtime.context.llm

    _, customer_email = parseaddr(
        state["sender"]
    )

    structured_llm = llm.with_structured_output(
        MemoryExtraction
    )

    prompt = EXTRACT_MEMORY_PROMPT.format(
        subject=state["subject"],
        body=state["body"],
        intent=state["intent"],
        reply=state["draft_reply"],
        context=state["context"]
    )

    result: MemoryExtraction = structured_llm.invoke(prompt)

    memory_service.save_interaction(
        thread_id=state["thread_id"],
        subject=state["subject"],
        customer_email=customer_email,
        intent=state["intent"],
        summary=result.summary,
        resolution=result.resolution,
        open_issue=result.open_issue,
        important_facts=result.important_facts
    )

    return {}