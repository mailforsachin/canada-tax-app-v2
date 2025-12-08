# Robust CSV upload service (patched: rental header fallbacks + employer auto-create)
import csv
import io
from typing import Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import text

# --- low-level helpers -----------------------------------------------------
def _create_upload_row(db: Session, *, user_id: int, upload_type: str, original_filename: str) -> int:
    q = text("""
        INSERT INTO uploads (user_id, upload_type, original_filename, rows_inserted, status, created_at)
        VALUES (:uid, :utype, :fname, 0, 'pending', NOW())
    """)
    res = db.execute(q, {"uid": user_id, "utype": upload_type, "fname": original_filename})
    db.commit()
    return int(res.lastrowid)

def _finalize_upload_row(db: Session, *, upload_id: int, rows_inserted: int, status: str):
    q = text("""
        UPDATE uploads SET rows_inserted = :rows, status = :status WHERE id = :upload_id
    """)
    db.execute(q, {"rows": rows_inserted, "status": status, "upload_id": upload_id})
    db.commit()

def _parse_csv_bytes(file_bytes: bytes):
    text_data = file_bytes.decode("utf-8-sig")
    f = io.StringIO(text_data)
    reader = csv.DictReader(f)
    return reader

# --- per-upload processors -------------------------------------------------
def _process_employment_csv(db: Session, *, user_id:int, tax_year:int, upload_id:int, reader):
    required = ["start_date", "end_date", "gross_pay"]  # employer_id handled specially (auto-create)
    rows = 0
    for row in reader:
        # skip blank rows
        if not any((v and str(v).strip()) for v in row.values()):
            continue
        # minimal validation for non-employer related required columns
        for col in required:
            if col not in row or row[col] == "" or row[col] is None:
                raise ValueError(f"Missing required column '{col}' in employment CSV")
        # Determine employer existence / create placeholder if missing
        try:
            requested_employer_id = int(row.get("employer_id") or 0)
        except Exception:
            requested_employer_id = 0

        if requested_employer_id == 0:
            # create placeholder employer for uploading user
            res = db.execute(text("""
                INSERT INTO employers (user_id, name, province_of_employment, created_at, remote_work_expected_t2200)
                VALUES (:uid, :name, :prov, NOW(), 0)
            """), {"uid": user_id, "name": f"Imported from CSV - employer {row.get('employer_id') or 'UNKNOWN'}", "prov": "ALL"})
            db.commit()
            requested_employer_id = int(res.lastrowid)
        else:
            r = db.execute(text("SELECT id FROM employers WHERE id=:eid"), {"eid": requested_employer_id}).fetchone()
            if r is None:
                # employer id referenced doesn't exist — create placeholder and use its id
                res = db.execute(text("""
                    INSERT INTO employers (user_id, name, province_of_employment, created_at, remote_work_expected_t2200)
                    VALUES (:uid, :name, :prov, NOW(), 0)
                """), {"uid": user_id, "name": f"Imported from CSV - employer {requested_employer_id}", "prov": "ALL"})
                db.commit()
                requested_employer_id = int(res.lastrowid)

        params = {
            "user_id": user_id,
            "employer_id": requested_employer_id,
            "start_date": row.get("start_date") or None,
            "end_date": row.get("end_date") or None,
            "gross_pay": float(row.get("gross_pay") or 0),
            "income_tax_withheld": float(row.get("income_tax_withheld") or 0) if row.get("income_tax_withheld") else None,
            "cpp_withheld": float(row.get("cpp_withheld") or 0) if row.get("cpp_withheld") else None,
            "ei_withheld": float(row.get("ei_withheld") or 0) if row.get("ei_withheld") else None,
            "source_type": "csv",
            "upload_id": upload_id,
            "tax_year": tax_year,
        }
        db.execute(text("""
            INSERT INTO employment_income
            (user_id, employer_id, start_date, end_date, gross_pay, income_tax_withheld, cpp_withheld, ei_withheld, source_type, upload_id, tax_year)
            VALUES (:user_id, :employer_id, :start_date, :end_date, :gross_pay, :income_tax_withheld, :cpp_withheld, :ei_withheld, :source_type, :upload_id, :tax_year)
        """), params)
        rows += 1
    db.commit()
    return rows

def _process_rental_csv(db: Session, *, user_id:int, tax_year:int, upload_id:int, reader):
    # Accept a number of gross column synonyms (provider CSVs vary)
    rows = 0
    for row in reader:
        if not any((v and str(v).strip()) for v in row.values()):
            continue
        # required: property_id and some gross column
        if "property_id" not in row or row.get("property_id") == "" or row.get("property_id") is None:
            raise ValueError("Missing required column 'property_id' in rental CSV")
        if not (row.get("gross_payout") or row.get("gross_rent") or row.get("gross") or row.get("gross_amount") or row.get("grosspayout")):
            raise ValueError("Missing required gross column in rental CSV (expected gross_payout or gross_rent)")

        # tolerant gross lookup
        gross_val = (row.get("gross_payout") or row.get("gross_rent") or row.get("gross") or row.get("gross_amount") or row.get("grosspayout") or 0)

        params = {
            "user_id": user_id,
            "property_id": int(row.get("property_id") or 0),
            "company_id": int(row.get("company_id") or 0) if row.get("company_id") else None,
            "platform": row.get("platform") or None,
            "unit_name": row.get("unit_name") or None,
            "province_of_supply": row.get("province_of_supply") or None,
            "start_date": row.get("start_date") or None,
            "end_date": row.get("end_date") or None,
            "nights": int(row.get("nights") or 0),
            "gross_payout": float(gross_val),
            "platform_fees": float(row.get("platform_fees") or 0) if row.get("platform_fees") else None,
            "gst_collected": float(row.get("gst_collected") or 0) if row.get("gst_collected") else None,
            "net_received": float(row.get("net_received") or 0) if row.get("net_received") else None,
            "is_short_term": 1 if str(row.get("is_short_term","")).lower() in ("1","true","yes") else 0,
            "source_type": "csv",
            "upload_id": upload_id,
            "tax_year": tax_year,
        }
        db.execute(text("""
            INSERT INTO rental_income
            (user_id, property_id, company_id, platform, unit_name, province_of_supply, start_date, end_date, nights,
             gross_payout, platform_fees, gst_collected, net_received, is_short_term, source_type, upload_id, tax_year)
            VALUES
            (:user_id, :property_id, :company_id, :platform, :unit_name, :province_of_supply, :start_date, :end_date, :nights,
             :gross_payout, :platform_fees, :gst_collected, :net_received, :is_short_term, :source_type, :upload_id, :tax_year)
        """), params)
        rows += 1
    db.commit()
    return rows

def _process_expenses_csv(db: Session, *, user_id:int, tax_year:int, upload_id:int, reader):
    # flexible expenses importer - expects amount and category minimally
    rows = 0
    for row in reader:
        if not any((v and str(v).strip()) for v in row.values()):
            continue
        amount = row.get("amount") or row.get("amt") or row.get("Amount")
        if amount is None or amount == "":
            raise ValueError("Missing required 'amount' column in expenses CSV")
        params = {
            "user_id": user_id,
            "company_id": int(row.get("company_id") or 0) if row.get("company_id") else None,
            "property_id": int(row.get("property_id") or 0) if row.get("property_id") else None,
            "category": row.get("category") or row.get("Category") or "other",
            "description": row.get("description") or None,
            "amount": float(amount),
            "year": int(row.get("year") or tax_year),
            "month": int(row.get("month") or 0) if row.get("month") else None,
            "occupants_count": int(row.get("occupants_count") or 0) if row.get("occupants_count") else None,
            "owner_share_percent": float(row.get("owner_share_percent") or 100),
            "business_use_percent": float(row.get("business_use_percent") or 0),
            "guest_only": 1 if str(row.get("guest_only","")).lower() in ("1","true","yes") else 0,
            "source_type": "csv",
            "upload_id": upload_id,
            "tax_year": tax_year,
        }
        db.execute(text("""
            INSERT INTO expenses
            (user_id, company_id, property_id, category, description, amount, year, month, occupants_count, owner_share_percent, business_use_percent, guest_only, source_type, upload_id, tax_year)
            VALUES
            (:user_id, :company_id, :property_id, :category, :description, :amount, :year, :month, :occupants_count, :owner_share_percent, :business_use_percent, :guest_only, :source_type, :upload_id, :tax_year)
        """), params)
        rows += 1
    db.commit()
    return rows


def _process_other_cra_csv(db: Session, *, user_id:int, tax_year:int, upload_id:int, reader):
    """
    Importer for other CRA items.
    Accepts common header names:
      - line_code OR line_number OR line
    Ensures we always supply a line_code value to the INSERT (fallback 'UNKNOWN').
    """
    rows = 0
    for row in reader:
        if not any((v and str(v).strip()) for v in row.values()):
            continue
        # Pick a value for line_code from possible headers, fallback to safe default.
        line_code = row.get("line_code") or row.get("line_number") or row.get("line") or "UNKNOWN"
        # description and amount as before
        description = row.get("description") or row.get("Description") or None
        amount = float(row.get("amount") or row.get("amt") or 0)
        params = {
            "user_id": user_id,
            "line_number": row.get("line_number") or None,
            "line_code": line_code,
            "description": description,
            "amount": amount,
            "tax_year": tax_year,
            "upload_id": upload_id,
            "source_type": "csv",
        }
        # include line_code column explicitly to avoid "no default value" errors
        db.execute(text("""
            INSERT INTO other_cra_items (user_id, line_number, line_code, description, amount, tax_year, upload_id, source_type)
            VALUES (:user_id, :line_number, :line_code, :description, :amount, :tax_year, :upload_id, :source_type)
        """), params)
        rows += 1
    db.commit()
    return rows


# --- orchestrator ----------------------------------------------------------
def process_upload(db: Session, *, user_id:int, tax_year:int, upload_type:str, filename:str, file_bytes:bytes) -> Dict[str,Any]:
    """
    Orchestrates the upload: create upload row, parse CSV, call the processor, finalize upload row, return result dict.
    """
    upload_id = _create_upload_row(db, user_id=user_id, upload_type=upload_type, original_filename=filename)
    try:
        reader = _parse_csv_bytes(file_bytes)
        if upload_type == "employment":
            rows = _process_employment_csv(db, user_id=user_id, tax_year=tax_year, upload_id=upload_id, reader=reader)
        elif upload_type == "rental":
            rows = _process_rental_csv(db, user_id=user_id, tax_year=tax_year, upload_id=upload_id, reader=reader)
        elif upload_type == "expenses":
            rows = _process_expenses_csv(db, user_id=user_id, tax_year=tax_year, upload_id=upload_id, reader=reader)
        elif upload_type in ("other-cra-items", "other"):
            rows = _process_other_cra_csv(db, user_id=user_id, tax_year=tax_year, upload_id=upload_id, reader=reader)
        else:
            raise ValueError("Unsupported upload_type: " + str(upload_type))
        _finalize_upload_row(db, upload_id=upload_id, rows_inserted=rows, status="done")
        return {"ok": True, "upload_id": upload_id, "rows_inserted": rows}
    except Exception as e:
        _finalize_upload_row(db, upload_id=upload_id, rows_inserted=0, status="error")
        return {"ok": False, "error": str(e)}

# --- compatibility wrappers expected by API ---------------------------------
def _call_process(db, user_id:int, tax_year:int, filename:str, file_bytes:bytes, upload_type:str):
    # prefer process_upload
    try:
        return process_upload(db=db, user_id=user_id, tax_year=tax_year, upload_type=upload_type, filename=filename, file_bytes=file_bytes)
    except Exception as e:
        return {"ok": False, "error": str(e)}

def handle_employment_upload(db, user_id:int, tax_year:int, filename:str, file_bytes:bytes):
    return _call_process(db, user_id, tax_year, filename, file_bytes, "employment")

def handle_rental_upload(db, user_id:int, tax_year:int, filename:str, file_bytes:bytes):
    return _call_process(db, user_id, tax_year, filename, file_bytes, "rental")

def handle_expenses_upload(db, user_id:int, tax_year:int, filename:str, file_bytes:bytes):
    return _call_process(db, user_id, tax_year, filename, file_bytes, "expenses")

def handle_other_cra_upload(db, user_id:int, tax_year:int, filename:str, file_bytes:bytes):
    return _call_process(db, user_id, tax_year, filename, file_bytes, "other-cra-items")
