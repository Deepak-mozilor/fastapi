import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from weather.weather.db.models.weather_model import (
    Base,
    WeatherData,
)  # Ensure this import path is correct

# Format: postgresql+asyncpg://user:password@host:port/dbname
DB_URL = "postgresql+asyncpg://postgres:1234@localhost:5432/weather_db"


async def init_models():
    engine = create_async_engine(DB_URL)
    async with engine.begin() as conn:
        # This creates the tables if they don't exist
        await conn.run_sync(Base.metadata.create_all)
    print("Table created successfully!")


if __name__ == "__main__":
    asyncio.run(init_models())
