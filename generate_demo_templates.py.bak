import csv
from pathlib import Path

base = Path("app/static/templates")
base.mkdir(parents=True, exist_ok=True)

def make_rows(fieldnames, kind):
    rows = []
    # generate 100 rows, cycling through years 2023-2027
    for i in range(1, 101):
        year = 2023 + (i % 5)
        row = {}
        for name in fieldnames:
            lower = name.lower()
            # tax year guesses
            if "year" in lower:
                row[name] = str(year)
            elif "start" in lower:
                row[name] = f"{year}-01-01"
            elif "end" in lower:
                row[name] = f"{year}-12-31"
            elif "date" in lower:
                row[name] = f"{year}-06-15"
            elif "gross_pay" in lower:
                row[name] = str(50000 + 1000 * (i % 20))
            elif "income_tax_withheld" in lower or "tax_withheld" in lower:
                row[name] = str(8000 + 200 * (i % 10))
            elif "cpp_withheld" in lower:
                row[name] = str(2500 + 50 * (i % 5))
            elif "ei_withheld" in lower:
                row[name] = str(900 + 20 * (i % 5))
            elif "gross_rent" in lower:
                row[name] = str(600 + 10 * (i % 12))
            elif "amount" in lower:
                row[name] = str(100 + 5 * (i % 30))
            elif "employer" in lower:
                row[name] = f"EMP-{(i % 5) + 1}"
            elif "property" in lower:
                row[name] = f"PROP-{(i % 8) + 1}"
            elif "category" in lower:
                if kind == "expenses":
                    cats = ["maintenance", "utilities", "mortgage_interest", "insurance"]
                    row[name] = cats[i % len(cats)]
                else:
                    row[name] = "general"
            elif "source_type" in lower:
                row[name] = "T4"
            elif "id" in lower:
                row[name] = str(i)
            else:
                # default text or numeric depending on kind
                if kind == "employment":
                    row[name] = "employment_sample"
                elif kind == "rental":
                    row[name] = "rental_sample"
                else:
                    row[name] = "expense_sample"
        rows.append(row)
    return rows

def regenerate_template(filename, kind):
    path = base / filename
    if not path.exists():
        print(f"Skipping {filename} (not found).")
        return
    with path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        try:
            header = next(reader)
        except StopIteration:
            print(f"{filename} is empty, using no header.")
            return
    rows = make_rows(header, kind)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=header)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Rewrote {filename} with {len(rows)} demo rows.")

regenerate_template("employment_template.csv", "employment")
regenerate_template("rental_template.csv", "rental")
regenerate_template("expenses_template.csv", "expenses")
