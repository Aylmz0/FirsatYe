import os
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text
from dotenv import load_dotenv

load_dotenv(dotenv_path="../infrastructure/.env")

# Default to localhost for local development, 'db' for docker
DB_HOST = os.getenv("POSTGRES_HOST", "localhost")
DB_USER = os.getenv("POSTGRES_USER", "firsatye_user")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "secure_password_123")
DB_NAME = os.getenv("POSTGRES_DB", "firsatye_db")
DB_PORT = os.getenv("POSTGRES_PORT", "5432")

DATABASE_URL = f"postgresql+asyncpg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def save_campaigns(campaigns: list):
    if not campaigns:
        return

    async with AsyncSessionLocal() as session:
        async with session.begin():
            for campaign in campaigns:
                # 1. Get or Create Platform
                result = await session.execute(
                    text("SELECT id FROM platforms WHERE name = :name"),
                    {"name": campaign['platform']}
                )
                platform_id = result.scalar()
                
                if not platform_id:
                    result = await session.execute(
                        text("INSERT INTO platforms (name) VALUES (:name) RETURNING id"),
                        {"name": campaign['platform']}
                    )
                    platform_id = result.scalar()

                # 2. Upsert Campaign
                # Using title as unique key for simplicity in this MVP
                await session.execute(
                    text("""
                        INSERT INTO campaigns (platform_id, title, description, discount_value, is_active, updated_at)
                        VALUES (:pid, :title, :desc, :disc, TRUE, NOW())
                        ON CONFLICT (id) DO UPDATE 
                        SET updated_at = NOW(), is_active = TRUE
                    """),
                    # Note: Real upsert needs a unique constraint on title or url. 
                    # For MVP, we might just insert or we need to add unique constraint to schema.
                    # Let's assume we just insert for now or check existence.
                    {
                        "pid": platform_id,
                        "title": campaign['title'],
                        "desc": campaign['description'],
                        "disc": campaign['discount']
                    }
                )
                
                # Better approach for MVP without unique constraint:
                # Check if exists by title and platform
                existing = await session.execute(
                    text("SELECT id FROM campaigns WHERE platform_id = :pid AND title = :title"),
                    {"pid": platform_id, "title": campaign['title']}
                )
                if not existing.scalar():
                     await session.execute(
                        text("""
                            INSERT INTO campaigns (platform_id, title, description, discount_value, is_active)
                            VALUES (:pid, :title, :desc, :disc, TRUE)
                        """),
                        {
                            "pid": platform_id,
                            "title": campaign['title'],
                            "desc": campaign['description'],
                            "disc": campaign['discount']
                        }
                    )
            
            # 3. Deactivate missing campaigns for this platform
            current_titles = [c['title'] for c in campaigns]
            if current_titles:
                await session.execute(
                    text("""
                        UPDATE campaigns 
                        SET is_active = FALSE 
                        WHERE platform_id = :pid 
                        AND title != ALL(:titles) 
                        AND is_active = TRUE
                    """),
                    {"pid": platform_id, "titles": current_titles}
                )
                     
    print(f"Saved {len(campaigns)} campaigns to database.")
