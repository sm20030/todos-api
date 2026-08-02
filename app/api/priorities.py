from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.crud import create_priority, get_priorities
from app.db.session import get_session
from app.schemas.todo import PriorityCreate, PriorityRead

router = APIRouter(prefix="/priorities", tags=["priorities"])


@router.get("", response_model=list[PriorityRead])
async def list_priorities(session: AsyncSession = Depends(get_session)):
    return await get_priorities(session)


@router.post("", response_model=PriorityRead, status_code=status.HTTP_201_CREATED)
async def add_priority(
    priority_data: PriorityCreate,
    session: AsyncSession = Depends(get_session),
):
    return await create_priority(session, priority_data)
