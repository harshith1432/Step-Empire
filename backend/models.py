from sqlalchemy import Column, String, Float, DateTime, ForeignKey, BigInteger, JSON, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from geoalchemy2 import Geometry
from datetime import datetime
import uuid
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    total_area_owned = Column(Float, default=0.0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    territories = relationship("Territory", back_populates="owner")
    gps_logs = relationship("GPSLog", back_populates="user")
    achievements = relationship("Achievement", back_populates="user")

class Territory(Base):
    __tablename__ = "territories"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    owner_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    # GEOMETRY(Polygon, 4326)
    polygon = Column(Geometry(geometry_type='POLYGON', srid=4326), nullable=False)
    area_size = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_captured_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    owner = relationship("User", back_populates="territories")

class GPSLog(Base):
    __tablename__ = "gps_logs"

    id = Column(BigInteger, primary_key=True, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    # GEOMETRY(Point, 4326)
    location = Column(Geometry(geometry_type='POINT', srid=4326), nullable=False)
    accuracy = Column(Float)
    speed = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="gps_logs")

class Achievement(Base):
    __tablename__ = "achievements"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    achievement_type = Column(String, nullable=False)
    earned_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="achievements")
