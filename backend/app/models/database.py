from sqlalchemy import Column, Integer, String, DateTime, Boolean, Float, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()

class Event(Base):
    __tablename__ = "events"
    
    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(String(255), unique=True, index=True, nullable=False)
    user_id = Column(String(255), nullable=False)
    event_creation_time = Column(DateTime(timezone=True), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    start_time_value = Column(DateTime(timezone=True), nullable=False)
    start_time_timezone = Column(String(100), nullable=False)
    all_day = Column(Boolean, default=False)
    duration_minutes = Column(Integer)
    location_raw = Column(String(500))
    location_venue = Column(String(255))
    location_street = Column(String(255))
    location_locality = Column(String(255))
    location_region = Column(String(100))
    location_country = Column(String(100))
    location_latitude = Column(Float)
    location_longitude = Column(Float)
    attendees = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

