
import psycopg2
import re
from datetime import datetime


# 1. تنظيف النصوص
def clean_text(value):
    if value is None or not value.strip():
        return None
    return value.strip()


# 2. تنظيف الأسعار والدفعة المقدمة
def clean_money(value):
    value = clean_text(value)

    if value is None:
        return None

    numbers = re.sub(r"[^\d]", "", value)
    return int(numbers) if numbers else None


# 3. استخراج المساحة بالمتر
def clean_area(value):
    value = clean_text(value)

    if value is None:
        return None

    match = re.search(r"([\d.]+)\s*sqm", value, re.IGNORECASE)

    return float(match.group(1)) if match else None


# 4. تنظيف غرف النوم
def clean_bedrooms(value):
    value = clean_text(value)

    if value is None:
        return None, False

    has_maid = "maid" in value.lower()

    if value.lower().startswith("studio"):
        return 0, has_maid

    match = re.match(r"(\d+)", value)

    if match:
        return int(match.group(1)), has_maid

    return None, has_maid


# 5. تنظيف الحمامات
def clean_bathrooms(value):
    value = clean_text(value)

    if value is None or value.lower() == "none":
        return None

    match = re.match(r"(\d+(?:\.\d+)?)", value)

    return float(match.group(1)) if match else None


# 6. تنظيف التاريخ
def clean_date(value):
    value = clean_text(value)

    if value is None:
        return None

    try:
        return datetime.strptime(value, "%d %b %Y").date()
    except ValueError:
        return None


# 7. تنفيذ عملية نقل البيانات
def transfer_data():

    connection = None

    try:
        connection = psycopg2.connect(
            host="localhost",
            database="real_estate_call_center",
            user="postgres",
            password="SMHBr#101535",
            port="5432"
        )

        cursor = connection.cursor()

        # التأكد من أن الجدول النهائي فارغ
        cursor.execute("SELECT COUNT(*) FROM properties")
        existing_count = cursor.fetchone()[0]

        if existing_count > 0:
            print("Properties table is not empty.")
            print("Transfer cancelled to avoid duplicate data.")
            return

        # قراءة البيانات الخام
        cursor.execute("""
            SELECT
                url,
                price,
                description,
                location,
                type,
                size,
                bedrooms,
                bathrooms,
                available_from,
                payment_method,
                down_payment
            FROM raw_property_listings
        """)

        rows = cursor.fetchall()

        print(f"Raw records found: {len(rows)}")

        cleaned_rows = []

        for row in rows:

            (
                url,
                price,
                description,
                location,
                property_type,
                size,
                bedrooms,
                bathrooms,
                available_from,
                payment_method,
                down_payment
            ) = row

            bedrooms_number, has_maid = clean_bedrooms(bedrooms)

            cleaned_rows.append((
                clean_text(url),
                clean_text(description),
                clean_text(location),
                clean_text(property_type),
                clean_money(price),
                clean_area(size),
                bedrooms_number,
                clean_text(bedrooms),
                has_maid,
                clean_bathrooms(bathrooms),
                clean_text(bathrooms),
                clean_date(available_from),
                clean_text(payment_method),
                clean_money(down_payment)
            ))

        # إدخال البيانات في الجدول النهائي
        cursor.executemany("""
            INSERT INTO properties (
                source_url,
                description,
                location,
                property_type,
                price,
                area_sqm,
                bedrooms,
                bedrooms_raw,
                has_maid_room,
                bathrooms,
                bathrooms_raw,
                available_from,
                payment_method,
                down_payment
            )
            VALUES (
                %s, %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s, %s
            )
            ON CONFLICT (source_url) DO NOTHING
        """, cleaned_rows)

        inserted_count = cursor.rowcount

        # اعتماد العملية
        connection.commit()

        print("========== TRANSFER COMPLETED ==========")
        print(f"Raw records: {len(rows)}")
        print(f"Inserted records: {inserted_count}")
        print(f"Skipped records: {len(rows) - inserted_count}")

        cursor.close()

    except Exception as error:

        if connection:
            connection.rollback()

        print("Transfer failed!")
        print(error)
        print("All changes were rolled back.")

    finally:
        if connection:
            connection.close()


if __name__ == "__main__":
    transfer_data()
