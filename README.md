# Canada Tax App v2 🇨🇦

A FastAPI-based backend application for calculating Canadian personal tax summaries from uploaded CSV data.

This is **Tax App v2 (MVP)** — focused on correctness, transparency, and extensibility.

---

## ✨ Key Features

- CSV uploads for:
  - Employment income (T4-style)
  - Rental income
  - Expenses (with business-use & ownership allocation)
  - Other CRA line items (deductions / adjustments)
- Live tax summary view (no stale cache)
- Optional “Run tax from uploads” recalculation
- Clean separation of:
  - Uploads
  - Tax engine
  - Summary rendering
- Designed for future multi-user support

---

## 🏗️ Architecture Overview


SV Uploads
↓
Database Tables (source of truth)
↓
Tax Engine (aggregations & calculations)
↓
Year Summary API
↓
Web UI (Summary page)
### Core Principles
- **Database is the source of truth**
- Summary GET endpoints always reflect current data
- Recalculation endpoint is optional (snapshot / audit use)

---

## 📁 Project Structure (Simplified)

app/
├── api/
│ └── v2/
│ ├── uploads.py
│ ├── tax.py
│ └── tax_year_summary_api.py
├── services/
│ ├── tax_engine.py
│ ├── year_summary.py
│ └── uploads.py
├── db/
│ └── session.py
├── core/
│ └── auth.py
└── main.py

---

## 🧮 Tax Calculation Logic (Current MVP)


taxable_income =
employment_income

rental_net_income

allowable_expenses

other_cra_deductions

---

## 🚀 API Endpoints (v2)


POST /api/v2/uploads/{type}?tax_year=YYYY
POST /api/v2/tax/run-from-uploads?tax_year=YYYY
GET /api/v2/tax/year-summary?tax_year=YYYY

---

## 🧪 Current Mode (MVP)

- Single-user execution (`user_id = 1`)
- Auth bypassed intentionally

---

## ⚠️ Disclaimer

Estimates only. Not a certified tax filing system.

---

## 👨‍💻 Author

Sachin Tewari
