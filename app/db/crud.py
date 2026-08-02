from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Priority, Todo
from app.schemas.todo import PriorityCreate, TodoCreate, TodoUpdate

# Default priorities seeded on startup when the table is empty.
DEFAULT_PRIORITIES = [
    {"name": "low", "level": 2, "color": "#22c55e"},
    {"name": "medium", "level": 1, "color": "#f59e0b"},
    {"name": "high", "level": 0, "color": "#ef4444"},
]


# ---------------------------------------------------------------------------
# Priorities
# ---------------------------------------------------------------------------
async def get_priorities(session: AsyncSession) -> list[Priority]:
    result = await session.execute(select(Priority).order_by(Priority.level))
    return list(result.scalars().all())


async def get_priority(session: AsyncSession, priority_id: int) -> Priority:
    result = await session.execute(select(Priority).where(Priority.id == priority_id))
    priority = result.scalar_one_or_none()
    if priority is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Priority with id {priority_id} not found",
        )
    return priority


async def create_priority(session: AsyncSession, priority_data: PriorityCreate) -> Priority:
    priority = Priority(**priority_data.model_dump())
    session.add(priority)
    await session.commit()
    await session.refresh(priority)
    return priority


async def seed_priorities(session: AsyncSession) -> None:
    """Insert the default priorities (low/medium/high) if the table is empty."""
    result = await session.execute(select(Priority.id).limit(1))
    if result.scalar_one_or_none() is not None:
        return

    session.add_all([Priority(**data) for data in DEFAULT_PRIORITIES])
    await session.commit()


async def _validate_priority(session: AsyncSession, priority_id: int | None) -> None:
    """Raise 400 if the referenced priority does not exist."""
    if priority_id is None:
        return
    await get_priority(session, priority_id)


# ---------------------------------------------------------------------------
# Todos
# ---------------------------------------------------------------------------
async def get_todos(session: AsyncSession) -> list[Todo]:
    result = await session.execute(select(Todo).order_by(Todo.id))
    return list(result.scalars().all())


async def get_todo(session: AsyncSession, todo_id: int) -> Todo:
    result = await session.execute(select(Todo).where(Todo.id == todo_id))
    todo = result.scalar_one_or_none()
    if todo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with id {todo_id} not found",
        )
    return todo


async def create_todo(session: AsyncSession, todo_data: TodoCreate) -> Todo:
    await _validate_priority(session, todo_data.priority_id)
    todo = Todo(
        title=todo_data.title,
        priority_id=todo_data.priority_id,
        due_date=todo_data.due_date,
    )
    session.add(todo)
    await session.commit()
    await session.refresh(todo)
    return todo


async def update_todo(
    session: AsyncSession, todo_id: int, update_data: TodoUpdate
) -> Todo:
    todo = await get_todo(session, todo_id)

    update_dict = update_data.model_dump(exclude_unset=True)
    if "priority_id" in update_dict:
        await _validate_priority(session, update_dict["priority_id"])

    for field, value in update_dict.items():
        setattr(todo, field, value)

    await session.commit()
    await session.refresh(todo)
    return todo


async def delete_todo(session: AsyncSession, todo_id: int) -> None:
    todo = await get_todo(session, todo_id)
    await session.delete(todo)
    await session.commit()
