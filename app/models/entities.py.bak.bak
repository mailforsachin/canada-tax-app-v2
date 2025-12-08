from sqlalchemy import Column, Integer, String, Float, Boolean, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base

class Company(Base):
    __tablename__ = "companies"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String(255))
    company_type = Column(String(50))
    province = Column(String(50))
    is_gst_registered = Column(Boolean)
    gst_number = Column(String(50))
    gst_registration_date = Column(Date)

class Property(Base):
    __tablename__ = "properties"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String(255))
    address = Column(String(255))
    province = Column(String(50))
    total_rooms = Column(Integer)
    has_basement = Column(Boolean)
    default_company_id = Column(Integer, ForeignKey("companies.id"))
    usage_type = Column(String(50))

class Expense(Base):
    __tablename__ = "expenses"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    company_id = Column(Integer, ForeignKey("companies.id"))
    property_id = Column(Integer, ForeignKey("properties.id"))
    category = Column(String(50))
    description = Column(String(255))
    amount = Column(Float)
    year = Column(Integer)
    month = Column(Integer)
    occupants_count = Column(Integer)
    owner_share_percent = Column(Float)
    business_use_percent = Column(Float)
    guest_only = Column(Boolean)
    source_type = Column(String(50))

class PropertyOccupancy(Base):
    __tablename__ = "property_occupancy"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    property_id = Column(Integer, ForeignKey("properties.id"))
    year = Column(Integer)
    month = Column(Integer)
    owner_occupied = Column(Boolean)
    owner_count = Column(Integer)
    guest_count = Column(Integer)
    guest_nights = Column(Integer)
    basement_rental = Column(Boolean)

class Employer(Base):
    __tablename__ = "employers"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String(255))
    province_of_employment = Column(String(50))
    remote_work_expected_t2200 = Column(Boolean)
