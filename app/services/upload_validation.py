import csv
from datetime import datetime
from io import TextIOWrapper
from typing import List, Dict, Any, Tuple, Optional, Iterable


# --------------------------
# Small helper for error dicts
# --------------------------
def err(row: int, col: Optional[str], msg: str) -> Dict[str, Any]:
    """
    row:  CSV row number (1-based; use 0 for file-level errors)
    col:  Column name, or None for general/file errors
    msg:  Human-readable message
    """
    return {"row": row, "column": col, "message": msg}


# --------------------------
# Generic CSV loader
# --------------------------
def load_csv(file) -> Tuple[List[Dict[str, str]], List[Dict[str, Any]]]:
    """
    Read a CSV FastAPI UploadFile into list-of-dicts.
    Returns (rows, errors).
    """
    try:
        file.file.seek(0)
        wrapper = TextIOWrapper(file.file, encoding="utf-8")
        reader = csv.DictReader(wrapper)
    except Exception:
        return [], [err(0, None, "Unable to read CSV. Ensure it is a proper comma-separated UTF-8 file.")]

    rows: List[Dict[str, str]] = list(reader)
    if not rows:
        return [], [err(0, None, "CSV appears to be empty.")]

    return rows, []


def _ensure_rows(file_or_rows: Any) -> Tuple[List[Dict[str, str]], List[Dict[str, Any]]]:
    """
    Helper so validators work whether you pass:
      - UploadFile (with .file), OR
      - already-loaded rows (list[dict])
    """
    # Looks like an UploadFile
    if hasattr(file_or_rows, "file"):
        return load_csv(file_or_rows)

    # Already a list-of-dicts
    if isinstance(file_or_rows, Iterable):
        try:
            first = next(iter(file_or_rows))
        except StopIteration:
            return [], [err(0, None, "CSV appears to be empty.")]
        if isinstance(first, dict):
            return list(file_or_rows), []
    # Fallback
    return [], [err(0, None, "Unexpected CSV input type received by validator.")]


# --------------------------
# Shared helpers
# --------------------------
def _check_required_headers(
    rows: List[Dict[str, str]],
    required: List[str],
) -> List[Dict[str, Any]]:
    if not rows:
        return [err(0, None, "CSV appears to be empty.")]

    headers = set(rows[0].keys())
    missing = [h for h in required if h not in headers]
    if missing:
        return [err(0, None, f"Missing required columns: {', '.join(missing)}")]

    return []


def _validate_date(value: str, row_index: int, col: str, errors: List[Dict[str, Any]]) -> None:
    value = (value or "").strip()
    if not value:
        errors.append(err(row_index, col, "Date is required (YYYY-MM-DD)."))
        return

    try:
        datetime.strptime(value, "%Y-%m-%d")
    except Exception:
        errors.append(err(row_index, col, f"Invalid date '{value}'. Expected YYYY-MM-DD."))


def _validate_number(value: str, row_index: int, col: str, errors: List[Dict[str, Any]]) -> None:
    value = (value or "").strip()
    if value == "":
        errors.append(err(row_index, col, "Numeric value is required."))
        return

    try:
        float(value)
    except Exception:
        errors.append(err(row_index, col, f"Invalid number '{value}'. Remove any text or symbols."))


# --------------------------
# Employment CSV validation
# --------------------------

REQUIRED_EMPLOYMENT_HEADERS = [
    "employer_id",
    "start_date",
    "end_date",
    "gross_pay",
    "income_tax_withheld",
    "cpp_withheld",
    "ei_withheld",
    "source_type",
]

# Adjust this as needed – these are just sane defaults
ALLOWED_SOURCE_TYPES = {
    "T4",
    "T4A",
    "OTHER",
}


def validate_employment_csv(
    file_or_rows: Any,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Validate Employment CSV.

    - Ensures required columns exist
    - Validates start_date / end_date
    - Validates numeric fields
    - Validates 'source_type' against a small dictionary
    """
    rows, errors = _ensure_rows(file_or_rows)
    if errors:
        return rows, errors

    header_errors = _check_required_headers(rows, REQUIRED_EMPLOYMENT_HEADERS)
    if header_errors:
        return rows, header_errors

    all_errors: List[Dict[str, Any]] = []

    for idx, row in enumerate(rows, start=2):  # 2 = first data row (header is row 1)
        _validate_date(row.get("start_date", ""), idx, "start_date", all_errors)
        _validate_date(row.get("end_date", ""), idx, "end_date", all_errors)

        for col in [
            "gross_pay",
            "income_tax_withheld",
            "cpp_withheld",
            "ei_withheld",
        ]:
            _validate_number(row.get(col, ""), idx, col, all_errors)

        src = (row.get("source_type") or "").strip().upper()
        if not src:
            all_errors.append(err(idx, "source_type", "source_type is required."))
        elif src not in ALLOWED_SOURCE_TYPES:
            allowed_str = ", ".join(sorted(ALLOWED_SOURCE_TYPES))
            all_errors.append(
                err(
                    idx,
                    "source_type",
                    f"Unexpected source_type '{src}'. Allowed values: {allowed_str}.",
                )
            )

    return rows, all_errors


# --------------------------
# Rental CSV validation
# --------------------------

REQUIRED_RENTAL_HEADERS = [
    "property_id",
    "start_date",
    "end_date",
    "gross_rent",
]


def validate_rental_csv(
    file_or_rows: Any,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Validate Rental CSV.

    - Ensures required columns exist
    - Validates start_date / end_date
    - Validates gross_rent (numeric)
    """
    rows, errors = _ensure_rows(file_or_rows)
    if errors:
        return rows, errors

    header_errors = _check_required_headers(rows, REQUIRED_RENTAL_HEADERS)
    if header_errors:
        return rows, header_errors

    all_errors: List[Dict[str, Any]] = []

    for idx, row in enumerate(rows, start=2):
        _validate_date(row.get("start_date", ""), idx, "start_date", all_errors)
        _validate_date(row.get("end_date", ""), idx, "end_date", all_errors)

        _validate_number(row.get("gross_rent", ""), idx, "gross_rent", all_errors)

    return rows, all_errors


# --------------------------
# Expenses CSV validation
# --------------------------

REQUIRED_EXPENSE_HEADERS = [
    "property_id",
    "expense_date",
    "expense_category",
    "amount",
]

ALLOWED_EXPENSE_CATEGORIES = {
    # Keep in sync with your template:
    "MORTGAGE_INTEREST",
    "PROPERTY_TAX",
    "INSURANCE",
    "REPAIRS_MAINTENANCE",
    "UTILITIES",
    "CONDO_FEES",
    "MANAGEMENT_FEES",
    "PROFESSIONAL_FEES",
    "TRAVEL",
    "OTHER",
}


def validate_expenses_csv(
    file_or_rows: Any,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Validate Expenses CSV.

    - Ensures required columns exist
    - Validates expense_date
    - Validates amount (numeric)
    - Validates expense_category against dictionary
    """
    rows, errors = _ensure_rows(file_or_rows)
    if errors:
        return rows, errors

    header_errors = _check_required_headers(rows, REQUIRED_EXPENSE_HEADERS)
    if header_errors:
        return rows, header_errors

    all_errors: List[Dict[str, Any]] = []

    for idx, row in enumerate(rows, start=2):
        _validate_date(row.get("expense_date", ""), idx, "expense_date", all_errors)
        _validate_number(row.get("amount", ""), idx, "amount", all_errors)

        cat = (row.get("expense_category") or "").strip().upper()
        if not cat:
            all_errors.append(err(idx, "expense_category", "expense_category is required."))
        elif cat not in ALLOWED_EXPENSE_CATEGORIES:
            allowed_str = ", ".join(sorted(ALLOWED_EXPENSE_CATEGORIES))
            all_errors.append(
                err(
                    idx,
                    "expense_category",
                    f"Unexpected expense_category '{cat}'. Allowed values: {allowed_str}.",
                )
            )

    return rows, all_errors
