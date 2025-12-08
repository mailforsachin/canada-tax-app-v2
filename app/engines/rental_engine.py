def compute_rental(db, user_id, tax_year):
    q = """
    SELECT SUM(net_received), SUM(platform_fees), SUM(gst_collected)
    FROM rental_income
    WHERE user_id=%s AND YEAR(start_date)=%s
    """
    net, fees, gst = db.execute(q, (user_id, tax_year)).fetchone()
    return {
        "net_rental": net or 0,
        "fees": fees or 0,
        "gst_collected": gst or 0
    }
