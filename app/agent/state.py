from typing import TypedDict

class EmailState(TypedDict):
    
    message_id: str # get a message from Gmail API
    thread_id: str # get a Gmail Conversation
    rfc_message_id: str # In-Reply-To / References
    sender: str
    customer_name: str
    subject: str
    body: str
    intent: str
    context: str
    draft_reply: str # llm email response
    reply_valid: bool # if response is valid
    approved: bool # if human accept to continue
    retry_count: int # retry counter
    error: str # if response is invalid
    memory: str # user episodic memory
    