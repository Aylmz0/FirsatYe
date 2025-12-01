from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.database import get_db

router = APIRouter()

@router.get("/campaigns")
async def get_campaigns(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(
            text("SELECT title, description, discount_value, target_url, image_url FROM campaigns WHERE is_active = TRUE OFFSET :skip LIMIT :limit"),
            {"skip": skip, "limit": limit}
        )
        campaigns = result.fetchall()
        
        return [
            {
                "title": c.title,
                "description": c.description,
                "discount": c.discount_value,
                "url": c.target_url,
                "image": c.image_url
            }
            for c in campaigns
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
