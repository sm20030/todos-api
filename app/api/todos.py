from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.crud import create_todo, delete_todo, get_todo, get_todos, update_todo
from app.db.session import get_session
from app.schemas.todo import TodoCreate, TodoRead, TodoUpdate

router = APIRouter(prefix="/todos", tags=["todos"])


@router.get("", response_model=list[TodoRead])
async def list_todos(session: AsyncSession = Depends(get_session)):
    todos = await get_todos(session)
    return todos


@router.get("/{todo_id}", response_model=TodoRead)
async def retrieve_todo(
    todo_id: int,
    session: AsyncSession = Depends(get_session),
):
    todo = await get_todo(session, todo_id)
    return todo


@router.post("", response_model=TodoRead, status_code=status.HTTP_201_CREATED)
async def add_todo(
    todo_data: TodoCreate,
    session: AsyncSession = Depends(get_session),
):
    todo = await create_todo(session, todo_data)
    return todo


@router.patch("/{todo_id}", response_model=TodoRead)
async def edit_todo(
    todo_id: int,
    update_data: TodoUpdate,
    session: AsyncSession = Depends(get_session),
):
    todo = await update_todo(session, todo_id, update_data)
    return todo


@router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_todo(
    todo_id: int,
    session: AsyncSession = Depends(get_session),
):
    await delete_todo(session, todo_id)
