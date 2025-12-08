def compute_credits(db, user_id, tax_year):
    q = """
    SELECT SUM(amount_estimate)
    FROM credit_claims
    WHERE user_id=%s AND tax_year=%s AND eligible=1
    """
    amt = db.execute(q, (user_id, tax_year)).fetchone()[0]
    return {"eligible_credits": amt or 0}
