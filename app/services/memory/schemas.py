from pydantic import BaseModel, Field


class MemoryExtraction(BaseModel):
    summary: str = Field(
        description="A concise one-sentence summary of the interaction."
    )

    resolution: str | None = Field(
        description="What was done or communicated to resolve the request."
    )

    open_issue: bool = Field(
        description="Whether the customer's issue remains unresolved."
    )

    important_facts: list[str] = Field(
        default_factory=list,
        description="Useful durable facts for future interactions."
    )