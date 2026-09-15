import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.todo import TodoCreate, TodoRead, TodoUpdate
from app.services.todos import create_todo, delete_todo, get_todo, list_todos, update_todo

router = APIRouter(prefix="/todos", tags=["todos"])


@router.post("", response_model=TodoRead, status_code=status.HTTP_201_CREATED)
async def create(payload: TodoCreate, session: AsyncSession = Depends(get_db)) -> TodoRead:
    return TodoRead.model_validate(await create_todo(session, payload))


@router.get("", response_model=list[TodoRead])
async def list_for_user(
    user_id: uuid.UUID,
    is_done: bool | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    session: AsyncSession = Depends(get_db),
) -> list[TodoRead]:
    todos = await list_todos(session, user_id, is_done, limit, offset)
    return [TodoRead.model_validate(todo) for todo in todos]


@router.get("/{todo_id}", response_model=TodoRead)
async def get(todo_id: uuid.UUID, session: AsyncSession = Depends(get_db)) -> TodoRead:
    return TodoRead.model_validate(await get_todo(session, todo_id))


@router.patch("/{todo_id}", response_model=TodoRead)
async def update(
    todo_id: uuid.UUID, payload: TodoUpdate, session: AsyncSession = Depends(get_db)
) -> TodoRead:
    return TodoRead.model_validate(await update_todo(session, todo_id, payload))


@router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete(todo_id: uuid.UUID, session: AsyncSession = Depends(get_db)) -> None:
    await delete_todo(session, todo_id)
