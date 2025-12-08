def compute_business(db, user_id, tax_year):
    q = """
    SELECT SUM(amount)
    FROM business_income
    WHERE user_id=%s AND YEAR(date)=%s
    """
    amt = db.execute(q, (user_id, tax_year)).fetchone()[0]
    return {"business_income": amt or 0}
