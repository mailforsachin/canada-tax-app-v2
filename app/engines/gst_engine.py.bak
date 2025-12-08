def compute_gst_position(rental, business):
    gst_collected = rental["gst_collected"]
    gst_owed = (business["business_income"] * 0.05)
    return {
        "gst_net": gst_collected - gst_owed
    }
