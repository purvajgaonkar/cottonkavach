"""
Database schema for the KapasKavach Review 1 prototype.

Only the entities needed for the core journey (mobile auth -> profile ->
scan -> result -> history) are fully implemented. Farm and Crop details are
kept as columns on FarmerProfile for now since each farmer currently has
exactly one farm and one crop; splitting them into separate `Farm` and
`Crop` tables is a straightforward follow-up once a farmer can register
multiple farms/fields, and the FarmActivity table is stubbed out ahead of
that module being built.
"""
import datetime
import uuid

from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship

from database.db import Base


def gen_id():
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=gen_id)
    mobile = Column(String, unique=True, index=True, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    profile = relationship("FarmerProfile", back_populates="user", uselist=False)
    scans = relationship("Scan", back_populates="user")


class FarmerProfile(Base):
    __tablename__ = "farmer_profiles"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, ForeignKey("users.id"), unique=True, nullable=False)

    # About the farmer
    name = Column(String, nullable=True)
    state = Column(String, nullable=True)
    district = Column(String, nullable=True)
    taluka = Column(String, nullable=True)
    village = Column(String, nullable=True)
    farming_experience_years = Column(Integer, nullable=True)

    # About the farm (future: split into a separate Farm table for
    # multi-farm support)
    farm_size_acres = Column(Float, nullable=True)
    soil_type = Column(String, nullable=True)
    irrigation_method = Column(String, nullable=True)

    # About the crop (future: split into a separate Crop table for
    # multi-crop / multi-season support)
    cotton_variety = Column(String, nullable=True)
    previous_crop = Column(String, nullable=True)
    sowing_date = Column(String, nullable=True)

    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    user = relationship("User", back_populates="profile")


class Scan(Base):
    """
    A single crop-image scan and its prediction. Prediction fields are
    embedded directly on the scan since today's model returns exactly one
    result per image. If a future model version returns multiple candidate
    predictions per scan, split this into Scan + Prediction (1:N) tables.
    """
    __tablename__ = "scans"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)

    image_filename = Column(String, nullable=True)

    prediction = Column(String, nullable=False)  # "disease" | "no_disease"
    confidence = Column(Float, nullable=False)
    model_version = Column(String, nullable=False)
    is_demo = Column(Boolean, default=True)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="scans")


class FarmActivity(Base):
    """
    Placeholder table for the future Farm Activity Log module (sowing,
    spraying, irrigation, harvest events). Not exposed via any API in
    Review 1 — included so the schema doesn't need to change later.
    """
    __tablename__ = "farm_activities"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    activity_type = Column(String, nullable=True)
    notes = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
