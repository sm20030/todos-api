from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Todo
from app.schemas.todo import TodoCreate, TodoUpdate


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
    todo = Todo(title=todo_data.title)
    session.add(todo)
    await session.commit()
    await session.refresh(todo)
    return todo


async def update_todo(
    session: AsyncSession, todo_id: int, update_data: TodoUpdate
) -> Todo:
    todo = await get_todo(session, todo_id)

    update_dict = update_data.model_dump(exclude_unset=True)
    for field, value in update_dict.items():
        setattr(todo, field, value)

    await session.commit()
    await session.refresh(todo)
    return todo


async def delete_todo(session: AsyncSession, todo_id: int) -> None:
    todo = await get_todo(session, todo_id)
    await session.delete(todo)
    await session.commit()
