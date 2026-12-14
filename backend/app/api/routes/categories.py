from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import col, select

from app.core.db import get_db
from app.models.labels import Category

router = APIRouter()


@router.get("/", response_model=list[Category])
async def list_categories(db: AsyncSession = Depends(get_db)):
    """
    All 9 fixed categories, ordered by display_order. This is the only
    category route -- categories are a permanently closed set, not
    growable, so there's no POST /categories/propose.
    """
    result = await db.execute(select(Category).order_by(col(Category.display_order)))
    return result.scalars().all()
