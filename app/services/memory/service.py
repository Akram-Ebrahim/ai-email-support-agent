from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db.models import CustomerInteraction
import logging
from app.core.logging import setup_logging

class MemoryService:

    def __init__(self, db: Session):

        setup_logging()

        self.logger = logging.getLogger(__name__)

        self.db = db

    def get_recent_interactions(self, customer_email: str, limit: int = 5) -> list[CustomerInteraction]:

        self.logger.info( "MEMORY | GET_RECENT | email=%s | limit=%s", customer_email, limit)

        statement = (
            select(CustomerInteraction)
            .where(
                CustomerInteraction.customer_email == customer_email
            )
            .order_by(
                CustomerInteraction.created_at.desc()
            )
            .limit(limit)
        )

        interactions = list(self.db.scalars(statement).all())

        self.logger.info( "MEMORY | GET_RECENT | found=%s", len(interactions))

        return interactions

    def save_interaction(
            self, 
            thread_id: str,
            subject: str,
            customer_email: str,
            intent: str,
            summary: str,
            resolution: str | None = None,
            open_issue: bool = False,
            important_facts: list | None = None
    ) -> CustomerInteraction:

        self.logger.info( "MEMORY | SAVE | thread_id=%s | email=%s | intent=%s", thread_id, customer_email, intent)

        interaction = CustomerInteraction(
            thread_id=thread_id,
            subject=subject,
            customer_email=customer_email,
            intent=intent,
            summary=summary,
            resolution=resolution,
            open_issue=open_issue,
            important_facts=important_facts
        )

        self.db.add(interaction)
        self.db.commit()
        self.db.refresh(interaction)

        self.logger.info( "MEMORY | SAVE | success | interaction_id=%s", interaction.id)

        return interaction

    def format_for_llm(
        self,
        interactions: list[CustomerInteraction],
    ) -> str:

        self.logger.info( "MEMORY | FORMAT_FOR_LLM | interactions=%s", len(interactions))

        if not interactions:

            self.logger.info( "MEMORY | FORMAT_FOR_LLM | no interactions")

            return "No previous interactions found."

        parts = []

        for interaction in interactions:

            parts.append(
                "\n".join([
                    f"Date: {interaction.created_at}",
                    f"Subject: {interaction.subject}",
                    f"Intent: {interaction.intent}",
                    f"Summary: {interaction.summary}",
                    f"Resolution: {interaction.resolution}",
                    f"Open Issue: {interaction.open_issue}"
                ])
            )

        result = "\n\n---\n\n".join(parts)

        self.logger.info( "MEMORY | FORMAT_FOR_LLM | output_length=%s", len(result))

        return result