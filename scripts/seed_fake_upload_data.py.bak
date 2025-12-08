from datetime import date
import random

from sqlalchemy import MetaData, select, insert
from app.db.session import engine

# Years we want fake data for
YEARS = [2021, 2022, 2023, 2024]


def get_metadata():
    md = MetaData()
    md.reflect(bind=engine)
    return md


def get_default_user_id(conn, metadata):
    users = metadata.tables["users"]

    # Prefer admin user if present
    admin_id = conn.execute(
        select(users.c.id).where(users.c.email == "admin@canadatax.app")
    ).scalar_one_or_none()
    if admin_id is not None:
        print(f"Using admin user id={admin_id}")
        return admin_id

    # Otherwise, first user
    uid = conn.execute(select(users.c.id).limit(1)).scalar_one_or_none()
    if uid is None:
        raise RuntimeError("No users found in the database. Create a user first.")
    print(f"Using first user id={uid}")
    return uid


def ensure_company(conn, metadata, user_id):
    companies = metadata.tables["companies"]
    existing = conn.execute(
        select(companies.c.id).where(companies.c.user_id == user_id)
    ).scalar_one_or_none()
    if existing is not None:
        print(f"Using existing company id={existing}")
        return existing

    res = conn.execute(
        insert(companies).values(
            user_id=user_id,
            name="Demo Company",
            company_type="sole_prop",
            province="AB",
            is_gst_registered=False,
            gst_number=None,
            gst_registration_date=None,
            created_at=date.today(),
            updated_at=date.today(),
        )
    )
    company_id = res.inserted_primary_key[0]
    print(f"Created company id={company_id}")
    return company_id


def ensure_property(conn, metadata, user_id, company_id):
    properties = metadata.tables["properties"]
    existing = conn.execute(
        select(properties.c.id).where(properties.c.user_id == user_id)
    ).scalar_one_or_none()
    if existing is not None:
        print(f"Using existing property id={existing}")
        return existing

    res = conn.execute(
        insert(properties).values(
            user_id=user_id,
            name="Demo Property",
            address="123 Demo Street, Edmonton, AB",
            province="AB",
            total_rooms=4,
            has_basement=False,
            default_company_id=company_id,
            usage_type="mixed",
            created_at=date.today(),
            updated_at=date.today(),
        )
    )
    property_id = res.inserted_primary_key[0]
    print(f"Created property id={property_id}")
    return property_id


def seed_employment_for_year(conn, md, user_id, year):
    uploads = md.tables["uploads"]
    employment_income = md.tables["employment_income"]
    employers = md.tables["employers"]

    # We'll create 4 T4-like chunks per year
    rows = []
    quarters = [(1, 3), (4, 6), (7, 9), (10, 12)]
    base_salary = 40000 + (year - 2021) * 3000

    for idx, (start_m, end_m) in enumerate(quarters, start=1):
        gross = base_salary / 4 + random.randint(-1000, 1000)
        tax = gross * 0.18
        cpp = gross * 0.05
        ei = gross * 0.015

        rows.append(
            {
                "start_date": date(year, start_m, 1),
                "end_date": date(year, end_m, 28),
                "gross_pay": round(gross, 2),
                "income_tax_withheld": round(tax, 2),
                "cpp_withheld": round(cpp, 2),
                "ei_withheld": round(ei, 2),
                "source_type": "slip",
            }
        )

    upload_res = conn.execute(
        insert(uploads).values(
            user_id=user_id,
            upload_type="employment",
            original_filename=f"employment_{year}_seed.csv",
            stored_path=None,
            rows_inserted=len(rows),
            status="success",
            created_at=date.today(),
        )
    )
    upload_id = upload_res.inserted_primary_key[0]

    # One employer per year
    emp_res = conn.execute(
        insert(employers).values(
            user_id=user_id,
            name=f"Demo Employer {year}",
            province_of_employment="AB",
            start_date=date(year, 1, 1),
            end_date=date(year, 12, 31),
            remote_work_expected_t2200=False,
            created_at=date.today(),
            updated_at=date.today(),
        )
    )
    employer_id = emp_res.inserted_primary_key[0]

    for r in rows:
        conn.execute(
            insert(employment_income).values(
                user_id=user_id,
                employer_id=employer_id,
                start_date=r["start_date"],
                end_date=r["end_date"],
                gross_pay=r["gross_pay"],
                income_tax_withheld=r["income_tax_withheld"],
                cpp_withheld=r["cpp_withheld"],
                ei_withheld=r["ei_withheld"],
                source_type=r["source_type"],
                upload_id=upload_id,
                created_at=date.today(),
                updated_at=date.today(),
            )
        )

    print(f"Seeded {len(rows)} employment rows for {year}")


def seed_rental_for_year(conn, md, user_id, year, property_id, company_id):
    uploads = md.tables["uploads"]
    rental_income = md.tables["rental_income"]

    # 8 bookings per year
    rows = []
    for i in range(1, 9):
        start_m = ((i - 1) % 12) + 1
        start_d = min(1 + (i * 3), 25)
        nights = random.randint(2, 7)
        gross = 120 * nights + random.randint(-40, 80)
        fees = gross * 0.12
        gst = gross * 0.05 if year >= 2022 else 0.0
        net = gross - fees + gst

        rows.append(
            {
                "platform": "Airbnb",
                "unit_name": f"Unit {i}",
                "province_of_supply": "AB",
                "start_date": date(year, start_m, start_d),
                "end_date": date(year, start_m, min(start_d + nights, 28)),
                "nights": nights,
                "gross_payout": round(gross, 2),
                "platform_fees": round(fees, 2),
                "gst_collected": round(gst, 2),
                "net_received": round(net, 2),
                "is_short_term": True,
                "source_type": "platform_export",
            }
        )

    upload_res = conn.execute(
        insert(uploads).values(
            user_id=user_id,
            upload_type="rental",
            original_filename=f"rental_{year}_seed.csv",
            stored_path=None,
            rows_inserted=len(rows),
            status="success",
            created_at=date.today(),
        )
    )
    upload_id = upload_res.inserted_primary_key[0]

    for r in rows:
        conn.execute(
            insert(rental_income).values(
                user_id=user_id,
                property_id=property_id,
                company_id=company_id,
                platform=r["platform"],
                unit_name=r["unit_name"],
                province_of_supply=r["province_of_supply"],
                start_date=r["start_date"],
                end_date=r["end_date"],
                nights=r["nights"],
                gross_payout=r["gross_payout"],
                platform_fees=r["platform_fees"],
                gst_collected=r["gst_collected"],
                net_received=r["net_received"],
                is_short_term=r["is_short_term"],
                source_type=r["source_type"],
                upload_id=upload_id,
                created_at=date.today(),
                updated_at=date.today(),
            )
        )

    print(f"Seeded {len(rows)} rental rows for {year}")


def seed_expenses_for_year(conn, md, user_id, year, property_id, company_id):
    uploads = md.tables["uploads"]
    expenses = md.tables["expenses"]

    categories = ["utilities", "maintenance", "supplies"]
    rows = []

    # 3 categories x 12 months = 36 rows per year
    for month in range(1, 13):
        for cat in categories:
            base = {"utilities": 150, "maintenance": 200, "supplies": 80}[cat]
            amount = base + random.randint(-20, 30)
            rows.append(
                {
                    "category": cat,
                    "description": f"{cat.capitalize()} for {year}-{month:02d}",
                    "amount": float(amount),
                    "year": year,
                    "month": month,
                    "occupants_count": 2,
                    "owner_share_percent": 100.0,
                    "business_use_percent": 60.0,
                    "guest_only": False,
                    "source_type": "manual",
                }
            )

    upload_res = conn.execute(
        insert(uploads).values(
            user_id=user_id,
            upload_type="expenses",
            original_filename=f"expenses_{year}_seed.csv",
            stored_path=None,
            rows_inserted=len(rows),
            status="success",
            created_at=date.today(),
        )
    )
    upload_id = upload_res.inserted_primary_key[0]

    for r in rows:
        conn.execute(
            insert(expenses).values(
                user_id=user_id,
                company_id=company_id,
                property_id=property_id,
                category=r["category"],
                description=r["description"],
                amount=r["amount"],
                year=r["year"],
                month=r["month"],
                occupants_count=r["occupants_count"],
                owner_share_percent=r["owner_share_percent"],
                business_use_percent=r["business_use_percent"],
                guest_only=r["guest_only"],
                source_type=r["source_type"],
                upload_id=upload_id,
                created_at=date.today(),
                updated_at=date.today(),
            )
        )

    print(f"Seeded {len(rows)} expenses rows for {year}")


def main():
    metadata = get_metadata()
    with engine.begin() as conn:
        user_id = get_default_user_id(conn, metadata)
        company_id = ensure_company(conn, metadata, user_id)
        property_id = ensure_property(conn, metadata, user_id, company_id)

        for year in YEARS:
            print(f"\n=== Seeding data for {year} ===")
            seed_employment_for_year(conn, metadata, user_id, year)
            seed_rental_for_year(conn, metadata, user_id, year, property_id, company_id)
            seed_expenses_for_year(conn, metadata, user_id, year, property_id, company_id)

    print("\nDone seeding fake upload data.")


if __name__ == "__main__":
    main()
