from sqlalchemy import Column, Integer, Text, DateTime
from sqlalchemy.sql import func

from app.db.session import Base


class TaxCalculation(Base):
    __tablename__ = "tax_calculations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True, nullable=False)
    tax_year = Column(Integer, index=True, nullable=False)

    # Stored as JSON/text in the DB – we load/parse it in year_summary.py
    result_json = Column(Text, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
