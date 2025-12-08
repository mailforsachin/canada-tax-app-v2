"""
Service layer for tax year summary.

This reuses the existing legacy implementation in app.api.v2.tax_summary.year_summary
so that the new router can call it with a user_id from auth instead of as a query param.
"""

from app.api.v2.tax_summary import year_summary as legacy_year_summary


def get_year_summary(user_id: int, tax_year: int):
    """
    Thin wrapper to reuse existing legacy year_summary implementation.
    """
    return legacy_year_summary(user_id=user_id, tax_year=tax_year)


def download_year_summary(user_id: int, tax_year: int):
    """
    Placeholder for a 'download' variant.

    For now, this simply returns the same payload as get_year_summary.
    Later you can replace this with CSV/Excel/PDF response generation.
    """
    return get_year_summary(user_id=user_id, tax_year=tax_year)
