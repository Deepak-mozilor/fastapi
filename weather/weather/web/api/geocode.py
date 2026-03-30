import csv
import io

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from weather.db.dependencies import get_db_session

from ...db.models.weather_model import WeatherData

__all__ = ["WeatherData"]


class WeatherCurrent(BaseModel):
    time: str
    temperature_2m: float
    relative_humidity_2m: int
    apparent_temperature: float
    wind_speed_10m: float
    weather_code: int


class Information(BaseModel):
    city: str
    current: WeatherCurrent


router = APIRouter()


@router.post("/addtodb")
async def addtodb(info: Information, db: AsyncSession = Depends(get_db_session)):

    new_entry = WeatherData(
        time=info.current.time,
        city=info.city,
        temperature=info.current.temperature_2m,
        humidity=info.current.relative_humidity_2m,
        feels=info.current.apparent_temperature,
        wind=info.current.wind_speed_10m,
        code=info.current.weather_code,
    )
    db.add(new_entry)

    try:
        await db.commit()
        await db.refresh(new_entry)
        return {"status": "success", "id": new_entry.id}

    except IntegrityError:
        await db.rollback()
        return {"status": "ignored", "message": "City already exists in database"}


@router.get("/download-csv")
async def download_csv(db: AsyncSession = Depends(get_db_session)):
    # 1. Fetch all data from the database

    query = select(WeatherData)
    result = await db.execute(query)

    records = result.scalars().all()

    stream = io.StringIO()
    writer = csv.writer(stream)

    writer.writerow(
        [
            "ID",
            "Time",
            "City",
            "Temperature",
            "Humidity",
            "Feels Like",
            "Wind Speed",
            "Weather Code",
        ]
    )

    for r in records:
        writer.writerow(
            [r.id, r.time, r.city, r.temperature, r.humidity, r.feels, r.wind, r.code]
        )

    return Response(
        content=stream.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=weather_history.csv"},
    )
