from sqlalchemy import Column, Float, Integer, String
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class WeatherData(Base):
    __tablename__ = "weather_data"

    id = Column(Integer, primary_key=True, index=True)
    time = Column(String)
    city = Column(String, unique=True)
    temperature = Column(Float)
    humidity = Column(Integer)
    feels = Column(Float)
    wind = Column(Integer)
    code = Column(Integer)
