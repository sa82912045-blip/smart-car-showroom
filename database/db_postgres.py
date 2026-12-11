
import os
import psycopg
from psycopg.rows import dict_row


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_connection():
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError(
            "DATABASE_URL is missing from environment variables."
        )

    return psycopg.connect(
        database_url,
        row_factory=dict_row
    )


# ==========================================
# CREATE DATABASE TABLES
# ==========================================

def create_database():

    statements = [
        """
        CREATE TABLE IF NOT EXISTS cars (
            id BIGSERIAL PRIMARY KEY,
            make TEXT,
            model TEXT,
            year INTEGER,
            price_lakh DOUBLE PRECISION,
            mileage_km BIGINT,
            city TEXT,
            condition TEXT,
            fuel TEXT,
            transmission TEXT
        )
        """,

        """
        CREATE TABLE IF NOT EXISTS selling_requests (
            id BIGSERIAL PRIMARY KEY,
            global_request_id BIGINT,
            customer_name TEXT,
            phone TEXT,
            make TEXT NOT NULL,
            model TEXT NOT NULL,
            year INTEGER NOT NULL,
            mileage_km BIGINT NOT NULL,
            fuel TEXT NOT NULL,
            transmission TEXT NOT NULL,
            estimated_price_lakh DOUBLE PRECISION NOT NULL,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """,

        """
        CREATE TABLE IF NOT EXISTS inspection_requests (
            id BIGSERIAL PRIMARY KEY,
            global_request_id BIGINT,
            customer_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            make TEXT NOT NULL,
            model TEXT NOT NULL,
            year INTEGER NOT NULL,
            city TEXT NOT NULL,
            preferred_date TEXT NOT NULL,
            notes TEXT,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """,

        """
        CREATE TABLE IF NOT EXISTS maintenance_requests (
            id BIGSERIAL PRIMARY KEY,
            global_request_id BIGINT,
            customer_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            make TEXT NOT NULL,
            model TEXT NOT NULL,
            year INTEGER NOT NULL,
            city TEXT NOT NULL,
            service_type TEXT NOT NULL,
            preferred_date TEXT NOT NULL,
            notes TEXT,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """,

        """
        CREATE TABLE IF NOT EXISTS car_listings (
            id BIGSERIAL PRIMARY KEY,
            seller_name TEXT NOT NULL,
            seller_phone TEXT NOT NULL,
            make TEXT NOT NULL,
            model TEXT NOT NULL,
            year INTEGER NOT NULL,
            price_lakh DOUBLE PRECISION NOT NULL,
            mileage_km BIGINT NOT NULL,
            city TEXT NOT NULL,
            condition TEXT NOT NULL,
            fuel TEXT NOT NULL,
            transmission TEXT NOT NULL,
            description TEXT,
            image_urls JSONB DEFAULT '[]'::jsonb,
            status TEXT NOT NULL DEFAULT 'pending'
                CHECK (
                    status IN (
                        'pending',
                        'approved',
                        'rejected',
                        'sold'
                    )
                ),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            approved_at TIMESTAMP
        )
        """,

        """
        CREATE TABLE IF NOT EXISTS request_sequence (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            next_id BIGINT NOT NULL
        )
        """
    ]

    with get_connection() as connection:
        with connection.cursor() as cursor:

            for statement in statements:
                cursor.execute(statement)

            cursor.execute("""
                SELECT COALESCE(MAX(global_request_id), 0) AS max_id
                FROM (
                    SELECT global_request_id FROM selling_requests
                    UNION ALL
                    SELECT global_request_id FROM inspection_requests
                    UNION ALL
                    SELECT global_request_id FROM maintenance_requests
                ) AS all_requests
            """)

            next_id = cursor.fetchone()["max_id"] + 1

            cursor.execute("""
                INSERT INTO request_sequence (id, next_id)
                VALUES (1, %s)
                ON CONFLICT (id)
                DO UPDATE SET next_id = GREATEST(
                    request_sequence.next_id,
                    EXCLUDED.next_id
                )
            """, (next_id,))

    print("PostgreSQL database created successfully!")


# ==========================================
# GLOBAL REQUEST ID
# ==========================================

def get_next_global_request_id(cursor):

    cursor.execute("""
        UPDATE request_sequence
        SET next_id = next_id + 1
        WHERE id = 1
        RETURNING next_id - 1 AS allocated_id
    """)

    result = cursor.fetchone()

    if result is None:
        raise RuntimeError(
            "Request sequence is not initialized."
        )

    return result["allocated_id"]


# ==========================================
# CARS
# ==========================================

def get_all_cars():

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT *
                FROM cars
                ORDER BY id DESC
            """)

            return cursor.fetchall()


def get_public_cars(limit=12):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT COUNT(*) AS total
                FROM cars
            """)

            total_cars = cursor.fetchone()["total"]

            cursor.execute("""
                SELECT *
                FROM cars
                ORDER BY id DESC
                LIMIT %s
            """, (limit,))

            cars = cursor.fetchall()

            return {
                "total_cars": total_cars,
                "cars": cars
            }


def add_car(
    make,
    model,
    year,
    price,
    mileage,
    city,
    condition,
    fuel,
    transmission
):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                INSERT INTO cars (
                    make,
                    model,
                    year,
                    price_lakh,
                    mileage_km,
                    city,
                    condition,
                    fuel,
                    transmission
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                make,
                model,
                year,
                price,
                mileage,
                city,
                condition,
                fuel,
                transmission
            ))


def delete_car(car_id):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                DELETE FROM cars
                WHERE id = %s
            """, (car_id,))

            return cursor.rowcount > 0


def update_car(
    car_id,
    make,
    model,
    year,
    price,
    mileage,
    city,
    condition,
    fuel,
    transmission
):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                UPDATE cars SET
                    make = %s,
                    model = %s,
                    year = %s,
                    price_lakh = %s,
                    mileage_km = %s,
                    city = %s,
                    condition = %s,
                    fuel = %s,
                    transmission = %s
                WHERE id = %s
            """, (
                make,
                model,
                year,
                price,
                mileage,
                city,
                condition,
                fuel,
                transmission,
                car_id
            ))

            return cursor.rowcount > 0


# ==========================================
# SELLING REQUESTS
# ==========================================

def save_selling_request(
    customer_name,
    phone,
    make,
    model,
    year,
    mileage,
    fuel,
    transmission,
    estimated_price
):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            global_id = get_next_global_request_id(cursor)

            cursor.execute("""
                INSERT INTO selling_requests (
                    global_request_id,
                    customer_name,
                    phone,
                    make,
                    model,
                    year,
                    mileage_km,
                    fuel,
                    transmission,
                    estimated_price_lakh
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                global_id,
                customer_name,
                phone,
                make,
                model,
                year,
                mileage,
                fuel,
                transmission,
                estimated_price
            ))

    return True


def get_all_selling_requests():

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT *
                FROM selling_requests
                ORDER BY global_request_id DESC
            """)

            return cursor.fetchall()


def update_selling_request_status(request_id, status):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                UPDATE selling_requests
                SET status = %s
                WHERE id = %s
            """, (status, request_id))

            return cursor.rowcount > 0


def delete_selling_request(request_id):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                DELETE FROM selling_requests
                WHERE id = %s
            """, (request_id,))

            return cursor.rowcount > 0


# ==========================================
# INSPECTION REQUESTS
# ==========================================

def save_inspection_request(
    customer_name,
    phone,
    make,
    model,
    year,
    city,
    preferred_date,
    notes
):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            global_id = get_next_global_request_id(cursor)

            cursor.execute("""
                INSERT INTO inspection_requests (
                    global_request_id,
                    customer_name,
                    phone,
                    make,
                    model,
                    year,
                    city,
                    preferred_date,
                    notes
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                global_id,
                customer_name,
                phone,
                make,
                model,
                year,
                city,
                preferred_date,
                notes
            ))

    return True


def get_all_inspection_requests():

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT *
                FROM inspection_requests
                ORDER BY global_request_id DESC
            """)

            return cursor.fetchall()


def update_inspection_request_status(request_id, status):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                UPDATE inspection_requests
                SET status = %s
                WHERE id = %s
            """, (status, request_id))

            return cursor.rowcount > 0


def delete_inspection_request(request_id):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                DELETE FROM inspection_requests
                WHERE id = %s
            """, (request_id,))

            return cursor.rowcount > 0


# ==========================================
# MAINTENANCE REQUESTS
# ==========================================

def save_maintenance_request(
    customer_name,
    phone,
    make,
    model,
    year,
    city,
    service_type,
    preferred_date,
    notes
):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            global_id = get_next_global_request_id(cursor)

            cursor.execute("""
                INSERT INTO maintenance_requests (
                    global_request_id,
                    customer_name,
                    phone,
                    make,
                    model,
                    year,
                    city,
                    service_type,
                    preferred_date,
                    notes
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                global_id,
                customer_name,
                phone,
                make,
                model,
                year,
                city,
                service_type,
                preferred_date,
                notes
            ))

    return True


def get_all_maintenance_requests():

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT *
                FROM maintenance_requests
                ORDER BY global_request_id DESC
            """)

            return cursor.fetchall()


def update_maintenance_request_status(request_id, status):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                UPDATE maintenance_requests
                SET status = %s
                WHERE id = %s
            """, (status, request_id))

            return cursor.rowcount > 0


def delete_maintenance_request(request_id):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                DELETE FROM maintenance_requests
                WHERE id = %s
            """, (request_id,))

            return cursor.rowcount > 0


# ==========================================
# CAR MARKETPLACE LISTINGS
# ==========================================

def add_car_listing(
    seller_name,
    seller_phone,
    make,
    model,
    year,
    price_lakh,
    mileage_km,
    city,
    condition,
    fuel,
    transmission,
    description
):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                INSERT INTO car_listings (
                    seller_name,
                    seller_phone,
                    make,
                    model,
                    year,
                    price_lakh,
                    mileage_km,
                    city,
                    condition,
                    fuel,
                    transmission,
                    description
                )
                VALUES (
                    %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s
                )
                RETURNING id
            """, (
                seller_name,
                seller_phone,
                make,
                model,
                year,
                price_lakh,
                mileage_km,
                city,
                condition,
                fuel,
                transmission,
                description
            ))

            result = cursor.fetchone()

            return result["id"]


def get_approved_car_listings(limit=50):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT *
                FROM car_listings
                WHERE status = 'approved'
                ORDER BY created_at DESC
                LIMIT %s
            """, (limit,))

            return cursor.fetchall()


def get_pending_car_listings():

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT *
                FROM car_listings
                WHERE status = 'pending'
                ORDER BY created_at ASC
            """)

            return cursor.fetchall()


def update_car_listing_status(listing_id, new_status):

    if new_status not in ("approved", "rejected"):
        raise ValueError("Invalid listing status.")

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                UPDATE car_listings
                SET
                    status = %s,
                    approved_at = CASE
                        WHEN %s = 'approved'
                        THEN CURRENT_TIMESTAMP
                        ELSE NULL
                    END
                WHERE id = %s
                  AND status = 'pending'
                RETURNING id
            """, (
                new_status,
                new_status,
                listing_id
            ))

            result = cursor.fetchone()

            return result is not None
