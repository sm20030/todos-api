from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Priority(Base):
    __tablename__ = "priorities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    # Lower `level` value means higher priority (e.g. 0 = high, 2 = low).
    level: Mapped[int] = mapped_column(Integer, default=0)
    # Optional hex color hint for UI rendering, e.g. "#f87171".
    color: Mapped[Optional[str]] = mapped_column(String(7), nullable=True)


class Todo(Base):
    __tablename__ = "todos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str]
    completed: Mapped[bool] = mapped_column(Boolean, default=False)
    # Optional due date for the todo, e.g. "2026-08-15T18:00:00Z".
    due_date: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    priority_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("priorities.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # lazy="joined" loads the priority in the same query, avoiding async
    # lazy-loading issues.
    priority: Mapped[Optional["Priority"]] = relationship(lazy="joined")
