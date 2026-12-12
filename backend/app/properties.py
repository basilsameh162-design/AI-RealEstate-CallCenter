
from app.database import get_connection


def get_all_properties(limit=None, offset=0):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        query = """
            SELECT
                id,

                COALESCE(property_type, 'شقة') ||
                CASE
                    WHEN location IS NOT NULL
                    THEN ' في ' || location
                    ELSE ''
                END AS title,

                location AS city,
                property_type,
                description,

                price,
                price_with_20_percent,

                area_sqm AS area,
                bedrooms,
                bathrooms,

                CASE
                    WHEN availability_status = 'available'
                    THEN TRUE
                    ELSE FALSE
                END AS available,

                availability_status,
                finishing,
                payment_method,

                area_name,

                price_per_sqm_no_finish,
                price_per_sqm_semi,
                price_per_sqm_lux,
                price_per_sqm_super_lux,

                building_number,
                street_name,
                apartment_number,

                has_elevator,
                has_garage,
                is_corner,

                direction,
                floor_number,
                floor_type,
                position

            FROM properties
            ORDER BY id
        """

        if limit is not None:
            query += " LIMIT %s OFFSET %s"
            cursor.execute(query, (limit, offset))
        else:
            cursor.execute(query)

        columns = [column[0] for column in cursor.description]

        results = [
            dict(zip(columns, row))
            for row in cursor.fetchall()
        ]

        return results

    finally:
        connection.close()





def get_available_locations():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        query = """
            SELECT DISTINCT
                area_name
            FROM properties
            WHERE
                availability_status = 'available'
                AND area_name IS NOT NULL
                AND TRIM(area_name) <> ''
            ORDER BY area_name;
        """

        cursor.execute(query)

        locations = [
            row[0]
            for row in cursor.fetchall()
        ]

        return locations

    finally:
        connection.close()





def get_available_finishing_options(area_name):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        query = """
            SELECT
                finishing,
                CASE finishing
                    WHEN 'على الطوب الأحمر'
                        THEN price_per_sqm_no_finish
                    WHEN 'نصف تشطيب'
                        THEN price_per_sqm_semi
                    WHEN 'لوكس'
                        THEN price_per_sqm_lux
                    WHEN 'سوبر لوكس'
                        THEN price_per_sqm_super_lux
                END AS price_per_sqm

            FROM properties

            WHERE
                area_name = %s
                AND availability_status = 'available'
                AND finishing IS NOT NULL

            GROUP BY
                finishing,
                price_per_sqm_no_finish,
                price_per_sqm_semi,
                price_per_sqm_lux,
                price_per_sqm_super_lux

            ORDER BY
                CASE finishing
                    WHEN 'على الطوب الأحمر' THEN 1
                    WHEN 'نصف تشطيب' THEN 2
                    WHEN 'لوكس' THEN 3
                    WHEN 'سوبر لوكس' THEN 4
                END;
        """

        cursor.execute(query, (area_name,))

        columns = [column[0] for column in cursor.description]

        results = [
            dict(zip(columns, row))
            for row in cursor.fetchall()
        ]

        return results

    finally:
        connection.close()

def get_available_area_range(area_name, finishing):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        query = """
            SELECT
                MIN(area_sqm) AS min_area,
                MAX(area_sqm) AS max_area

            FROM properties

            WHERE
                area_name = %s
                AND finishing = %s
                AND availability_status = 'available';
        """

        cursor.execute(query, (area_name, finishing))

        result = cursor.fetchone()

        if result is None or result[0] is None:
            return None

        return {
            "min_area": float(result[0]),
            "max_area": float(result[1])
        }

    finally:
        connection.close()

def get_available_bedroom_options(area_name, finishing, min_area, max_area):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        query = """
            SELECT DISTINCT bedrooms

            FROM properties

            WHERE
                area_name = %s
                AND finishing = %s
                AND area_sqm BETWEEN %s AND %s
                AND availability_status = 'available'
                AND bedrooms IS NOT NULL

            ORDER BY bedrooms;
        """

        cursor.execute(
            query,
            (area_name, finishing, min_area, max_area)
        )

        return [row[0] for row in cursor.fetchall()]

    finally:
        connection.close()

def get_available_bathroom_options(
    area_name,
    finishing,
    min_area,
    max_area,
    bedrooms
):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        query = """
            SELECT DISTINCT bathrooms

            FROM properties

            WHERE
                area_name = %s
                AND finishing = %s
                AND area_sqm BETWEEN %s AND %s
                AND bedrooms = %s
                AND availability_status = 'available'
                AND bathrooms IS NOT NULL

            ORDER BY bathrooms;
        """

        cursor.execute(
            query,
            (area_name, finishing, min_area, max_area, bedrooms)
        )

        return [float(row[0]) for row in cursor.fetchall()]

    finally:
        connection.close()

def get_available_floor_options(
    area_name,
    finishing,
    min_area,
    max_area,
    bedrooms,
    bathrooms
):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        query = """
    SELECT DISTINCT
        floor_type,
        CASE floor_type
            WHEN 'أرضي' THEN 1
            WHEN 'متكرر' THEN 2
            WHEN 'أخير' THEN 3
            ELSE 4
        END AS floor_order

    FROM properties

    WHERE
        area_name = %s
        AND finishing = %s
        AND area_sqm BETWEEN %s AND %s
        AND bedrooms = %s
        AND bathrooms = %s
        AND availability_status = 'available'
        AND floor_type IS NOT NULL

    ORDER BY floor_order;
"""

        cursor.execute(
            query,
            (
                area_name,
                finishing,
                min_area,
                max_area,
                bedrooms,
                bathrooms
            )
        )

        return [row[0] for row in cursor.fetchall()]

    finally:
        connection.close()




