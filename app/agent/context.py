from dataclasses import dataclass

# Agent Runtime Context
@dataclass
class AgentContext:
    gmail_client: object
    llm: object
    llm_judge: object
    settings: object
    retriever: object
    memory_service: object
