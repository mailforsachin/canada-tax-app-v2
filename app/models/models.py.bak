from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    DateTime,
    Float,
    Boolean,
    ForeignKey,
    DECIMAL,
)
from sqlalchemy.orm import relationship
from app.db.session import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    province_of_residence = Column(String(50))
    created_at = Column(DateTime)
    updated_at = Column(DateTime)


class EmploymentIncome(Base):
    __tablename__ = "employment_income"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    employer_id = Column(Integer, ForeignKey("employers.id"), index=True, nullable=False)
    start_date = Column(Date)
    end_date = Column(Date)
    gross_pay = Column(DECIMAL(12, 2), nullable=False)
    income_tax_withheld = Column(DECIMAL(12, 2))
    cpp_withheld = Column(DECIMAL(12, 2))
    ei_withheld = Column(DECIMAL(12, 2))
    source_type = Column(String(50), nullable=False)
    upload_id = Column(Integer)
    created_at = Column(DateTime)
    updated_at = Column(DateTime)


class RentalIncome(Base):
    __tablename__ = "rental_income"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    property_id = Column(Integer, ForeignKey("properties.id"), index=True, nullable=False)
    company_id = Column(Integer, ForeignKey("companies.id"), index=True)
    platform = Column(String(50))
    unit_name = Column(String(255))
    province_of_supply = Column(String(50))
    start_date = Column(Date)
    end_date = Column(Date)
    nights = Column(Integer)
    gross_payout = Column(DECIMAL(12, 2), nullable=False)
    platform_fees = Column(DECIMAL(12, 2))
    gst_collected = Column(DECIMAL(12, 2))
    net_received = Column(DECIMAL(12, 2))
    is_short_term = Column(Boolean, nullable=False)
    source_type = Column(String(50), nullable=False)
    upload_id = Column(Integer)
    created_at = Column(DateTime)
    updated_at = Column(DateTime)


class BusinessIncome(Base):
    __tablename__ = "business_income"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    company_id = Column(Integer, ForeignKey("companies.id"), index=True, nullable=False)
    description = Column(String(255))
    date = Column(Date)
    amount = Column(DECIMAL(12, 2), nullable=False)
    source_type = Column(String(50), nullable=False)
    created_at = Column(DateTime)
    updated_at = Column(DateTime)


class RRSPContribution(Base):
    __tablename__ = "rrsp_contributions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    tax_year = Column(Integer, nullable=False)
    amount = Column(DECIMAL(12, 2), nullable=False)
    is_carryforward = Column(Boolean, nullable=False)
    created_at = Column(DateTime)


class TFSAContribution(Base):
    __tablename__ = "tfsa_contributions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    tax_year = Column(Integer, nullable=False)
    amount = Column(DECIMAL(12, 2), nullable=False)
    created_at = Column(DateTime)


class CreditClaim(Base):
    __tablename__ = "credit_claims"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    tax_year = Column(Integer, nullable=False)
    credit_type = Column(String(50), nullable=False)
    description = Column(String(255))
    eligible = Column(Boolean, nullable=False)
    amount_estimate = Column(DECIMAL(12, 2))
    created_at = Column(DateTime)
