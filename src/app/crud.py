from typing import Any, List, Optional, Type

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

ModelType = Type[Any]
CreateSchemaType = Type[BaseModel]


def create(db: Session, model: ModelType, data: CreateSchemaType) -> Any:
    obj = model(**data.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def get(db: Session, model: ModelType, id: Any) -> Optional[Any]:
    return db.get(model, id)


def get_multi(db: Session, model: ModelType, skip: int = 0, limit: int = 100) -> List[Any]:
    return db.execute(select(model).offset(skip).limit(limit)).scalars().all()


def update(db: Session, model: ModelType, id: Any, data: CreateSchemaType) -> Optional[Any]:
    obj = db.get(model, id)
    if not obj:
        return None
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(obj, field, value)
    db.commit()
    db.refresh(obj)
    return obj


def remove(db: Session, model: ModelType, id: Any) -> Optional[Any]:
    obj = db.get(model, id)
    if not obj:
        return None
    db.delete(obj)
    db.commit()
    return obj
