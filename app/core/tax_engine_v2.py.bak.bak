from .database import get_db
from app.engines.employment_engine import compute_employment
from app.engines.rental_engine import compute_rental
from app.engines.business_engine import compute_business
from app.engines.credits_engine import compute_credits
from app.engines.gst_engine import compute_gst_position
from app.engines.property_split_engine import allocate_property_costs

FEDERAL_2025 = [(0, 0.15), (55867, 0.205), (111733, 0.26), (173205, 0.29)]
AB_2025 = [(0, 0.10), (148269, 0.12), (177922, 0.13)]  # simplified

def bracket_tax(income, brackets):
    tax = 0
    prev = 0
    for limit, rate in brackets:
        if income > limit:
            tax += (min(income, limit) - prev) * rate
            prev = limit
    return tax

def calculate_tax(db, user_id, tax_year):
    emp = compute_employment(db, user_id, tax_year)
    rent = compute_rental(db, user_id, tax_year)
    biz = compute_business(db, user_id, tax_year)
    credits = compute_credits(db, user_id, tax_year)

    gross = (emp["gross_income"] or 0) + (rent["net_rental"] or 0) + (biz["business_income"] or 0)
    taxable = gross - credits["eligible_credits"]

    fed = bracket_tax(taxable, FEDERAL_2025)
    prov = bracket_tax(taxable, AB_2025)

    return {
        "components": {
            "employment": emp,
            "rental": rent,
            "business": biz,
            "credits": credits
        },
        "summary": {
            "gross_income": gross,
            "taxable_income": taxable,
            "federal_tax": fed,
            "provincial_tax": prov,
            "total_tax": fed + prov
        }
    }
