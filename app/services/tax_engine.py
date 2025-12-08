from typing import Dict, Any
from sqlalchemy.orm import Session

# We use the real engine logic from app.core.tax_engine
from app.core.tax_engine import calculate_tax_summary as _core_calculate_tax_summary


def calculate_tax_summary(db: Session, user_id: int, tax_year: int) -> Dict[str, Any]:
    """
    Thin wrapper used by API layer.

    Delegates to app.core.tax_engine.calculate_tax_summary,
    which does:
      - DB aggregation (employment, rental, business, RRSP, TFSA, credits)
      - CRA-style bracket tax (federal + Alberta)
      - property_breakdown
      - tax_calculations logging
    """
    return _core_calculate_tax_summary(db, user_id, tax_year)
