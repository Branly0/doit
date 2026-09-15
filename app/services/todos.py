import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.todo import Todo
from app.schemas.todo import TodoCreate, TodoFields, TodoUpdate


async def create_todo(session: AsyncSession, data: TodoCreate) -> Todo:
    todo = Todo(**data.model_dump())
    session.add(todo)
    await session.commit()
    await session.refresh(todo)
    return todo


async def list_todos(
    session: AsyncSession, user_id: uuid.UUID, is_done: bool | None, limit: int, offset: int
) -> list[Todo]:
    query = select(Todo).where(Todo.user_id == user_id)
    if is_done is not None:
        query = query.where(Todo.is_done == is_done)
    result = await session.scalars(query.order_by(Todo.created_at.desc()).limit(limit).offset(offset))
    return list(result)


async def get_todo(session: AsyncSession, todo_id: uuid.UUID) -> Todo:
    todo = await session.get(Todo, todo_id)
    if todo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    return todo


async def update_todo(session: AsyncSession, todo_id: uuid.UUID, data: TodoUpdate) -> Todo:
    todo = await get_todo(session, todo_id)
    changes = data.model_dump(exclude_unset=True)
    merged = {
        field: changes.get(field, getattr(todo, field))
        for field in TodoFields.model_fields
    }
    TodoFields.model_validate(merged)
    for field, value in changes.items():
        setattr(todo, field, value)
    await session.commit()
    await session.refresh(todo)
    return todo


async def delete_todo(session: AsyncSession, todo_id: uuid.UUID) -> None:
    todo = await get_todo(session, todo_id)
    await session.delete(todo)
    await session.commit()
