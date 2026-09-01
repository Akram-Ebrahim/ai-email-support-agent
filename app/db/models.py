import datetime
from sqlalchemy import (
    Integer, 
    String, 
    Boolean, 
    Text, 
    JSON,
    DateTime 
)
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class CustomerInteraction(Base):

    __tablename__ = "customer_interactions"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    customer_email: Mapped[str] = mapped_column(
        String(320),
        index=True,
        nullable=False
    )

    thread_id: Mapped[str] = mapped_column(
        String(255),
        index=True,
        nullable=False,
    )

    subject: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    intent: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    summary: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    resolution: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    open_issue: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    important_facts: Mapped[list | None] = mapped_column(
        JSON,
        nullable=True,
    )

    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime,
        default=datetime.datetime.now(datetime.timezone.utc),
        nullable=False,
    )