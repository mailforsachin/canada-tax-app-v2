def compute_employment(db, user_id, tax_year):
    q = """
    SELECT SUM(gross_pay), SUM(income_tax_withheld),
           SUM(cpp_withheld), SUM(ei_withheld)
    FROM employment_income
    WHERE user_id=%s AND YEAR(start_date)=%s
    """
    gross, tax, cpp, ei = db.execute(q, (user_id, tax_year)).fetchone()
    return {
        "gross_income": gross or 0,
        "tax_withheld": tax or 0,
        "cpp": cpp or 0,
        "ei": ei or 0
    }
