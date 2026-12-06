
import sqlite3
from pathlib import Path

# Always use the same database file
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "cars.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def add_missing_columns(cursor, table_name, columns):
    cursor.execute(f"PRAGMA table_info({table_name})")
    existing = {row["name"] for row in cursor.fetchall()}

    for column_name, column_type in columns.items():
        if column_name not in existing:
            cursor.execute(
                f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}"
            )


def create_database():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Cars inventory
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cars (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                make TEXT,
                model TEXT,
                year INTEGER,
                price_lakh REAL,
                mileage_km INTEGER,
                city TEXT,
                condition TEXT,
                fuel TEXT,
                transmission TEXT
            )
        """)

        add_missing_columns(cursor, "cars", {
            "fuel": "TEXT",
            "transmission": "TEXT"
        })

        # Selling requests
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS selling_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                global_request_id INTEGER,
                customer_name TEXT,
                phone TEXT,
                make TEXT NOT NULL,
                model TEXT NOT NULL,
                year INTEGER NOT NULL,
                mileage_km INTEGER NOT NULL,
                fuel TEXT NOT NULL,
                transmission TEXT NOT NULL,
                estimated_price_lakh REAL NOT NULL,
                status TEXT DEFAULT 'Pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        add_missing_columns(cursor, "selling_requests", {
            "global_request_id": "INTEGER",
            "customer_name": "TEXT",
            "phone": "TEXT"
        })

        # Inspection requests
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS inspection_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                global_request_id INTEGER,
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
        """)

        add_missing_columns(cursor, "inspection_requests", {
            "global_request_id": "INTEGER"
        })

        # Maintenance requests
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS maintenance_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                global_request_id INTEGER,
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
        """)

        add_missing_columns(cursor, "maintenance_requests", {
            "global_request_id": "INTEGER"
        })

        # Shared request ID sequence
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS request_sequence (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                next_id INTEGER NOT NULL
            )
        """)

        # Give existing requests global IDs if they do not have one
        cursor.execute("""
            SELECT COALESCE(MAX(global_request_id), 0)
            FROM (
                SELECT global_request_id FROM selling_requests
                UNION ALL
                SELECT global_request_id FROM inspection_requests
                UNION ALL
                SELECT global_request_id FROM maintenance_requests
            )
        """)
        max_global_id = cursor.fetchone()[0]

        next_id = max_global_id + 1

        cursor.execute("""
            INSERT OR IGNORE INTO request_sequence (id, next_id)
            VALUES (1, ?)
        """, (next_id,))

        cursor.execute("""
            UPDATE request_sequence
            SET next_id = MAX(next_id, ?)
            WHERE id = 1
        """, (next_id,))

        # Assign IDs to older requests that have no global ID
        for table in (
            "selling_requests",
            "inspection_requests",
            "maintenance_requests"
        ):
            cursor.execute(f"""
                SELECT id FROM {table}
                WHERE global_request_id IS NULL
                ORDER BY id
            """)
            old_ids = [row["id"] for row in cursor.fetchall()]

            for request_id in old_ids:
                cursor.execute("""
                    SELECT next_id FROM request_sequence WHERE id = 1
                """)
                global_id = cursor.fetchone()["next_id"]

                cursor.execute(f"""
                    UPDATE {table}
                    SET global_request_id = ?
                    WHERE id = ?
                """, (global_id, request_id))

                cursor.execute("""
                    UPDATE request_sequence
                    SET next_id = ?
                    WHERE id = 1
                """, (global_id + 1,))

        # Add sample cars only if inventory is empty
        cursor.execute("SELECT COUNT(*) AS total FROM cars")

        if cursor.fetchone()["total"] == 0:
            sample_cars = [
                ("Toyota", "Corolla", 2018, 45, 65000,
                 "Lahore", "Used", "Petrol", "Manual"),
                ("Honda", "Civic", 2019, 55, 50000,
                 "Lahore", "Used", "Petrol", "Automatic"),
                ("Suzuki", "Alto", 2022, 25, 30000,
                 "Islamabad", "Used", "Petrol", "Manual"),
                ("Toyota", "Yaris", 2021, 42, 40000,
                 "Karachi", "Used", "Petrol", "Automatic"),
                ("Honda", "City", 2020, 38, 45000,
                 "Lahore", "Used", "Petrol", "Automatic")
            ]

            cursor.executemany("""
                INSERT INTO cars (
                    make, model, year, price_lakh,
                    mileage_km, city, condition, fuel, transmission
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, sample_cars)

        connection.commit()
        print("Database created and updated successfully!")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_next_global_request_id(cursor):
    cursor.execute("""
        SELECT next_id FROM request_sequence WHERE id = 1
    """)
    result = cursor.fetchone()

    if result is None:
        raise Exception("Request sequence is not initialized.")

    global_id = result["next_id"]

    cursor.execute("""
        UPDATE request_sequence SET next_id = ? WHERE id = 1
    """, (global_id + 1,))

    return global_id


def get_all_cars():
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM cars ORDER BY id DESC")
        return [dict(row) for row in cursor.fetchall()]
def get_public_cars(limit=12):
    with get_connection() as connection:
        cursor = connection.cursor()

        cursor.execute("SELECT COUNT(*) FROM cars")
        total_cars = cursor.fetchone()[0]

        cursor.execute(
            "SELECT * FROM cars ORDER BY id DESC LIMIT ?",
            (limit,)
        )

        cars = [dict(row) for row in cursor.fetchall()]

        return {
            "total_cars": total_cars,
            "cars": cars
        }



def add_car(make, model, year, price, mileage,
            city, condition, fuel, transmission):
    with get_connection() as connection:
        connection.execute("""
            INSERT INTO cars (
                make, model, year, price_lakh,
                mileage_km, city, condition, fuel, transmission
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            make, model, year, price, mileage,
            city, condition, fuel, transmission
        ))


def delete_car(car_id):
    with get_connection() as connection:
        connection.execute(
            "DELETE FROM cars WHERE id = ?", (car_id,)
        )


def update_car(car_id, make, model, year, price, mileage,
               city, condition, fuel, transmission):
    with get_connection() as connection:
        connection.execute("""
            UPDATE cars SET
                make = ?, model = ?, year = ?, price_lakh = ?,
                mileage_km = ?, city = ?, condition = ?,
                fuel = ?, transmission = ?
            WHERE id = ?
        """, (
            make, model, year, price, mileage,
            city, condition, fuel, transmission, car_id
        ))


def save_selling_request(customer_name, phone, make, model, year,
                         mileage, fuel, transmission, estimated_price):
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute("BEGIN IMMEDIATE")

        global_id = get_next_global_request_id(cursor)

        cursor.execute("""
            INSERT INTO selling_requests (
                global_request_id, customer_name, phone, make, model,
                year, mileage_km, fuel, transmission, estimated_price_lakh
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            global_id, customer_name, phone, make, model,
            year, mileage, fuel, transmission, estimated_price
        ))

    return True


def get_all_selling_requests():
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT * FROM selling_requests
            ORDER BY global_request_id DESC
        """)
        return [dict(row) for row in cursor.fetchall()]


def update_selling_request_status(request_id, status):
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute("""
            UPDATE selling_requests SET status = ? WHERE id = ?
        """, (status, request_id))
        return cursor.rowcount > 0


def save_inspection_request(customer_name, phone, make, model, year,
                            city, preferred_date, notes):
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute("BEGIN IMMEDIATE")

        global_id = get_next_global_request_id(cursor)

        cursor.execute("""
            INSERT INTO inspection_requests (
                global_request_id, customer_name, phone, make, model,
                year, city, preferred_date, notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            global_id, customer_name, phone, make, model,
            year, city, preferred_date, notes
        ))

    return True


def get_all_inspection_requests():
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT * FROM inspection_requests
            ORDER BY global_request_id DESC
        """)
        return [dict(row) for row in cursor.fetchall()]


def update_inspection_request_status(request_id, status):
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute("""
            UPDATE inspection_requests SET status = ? WHERE id = ?
        """, (status, request_id))
        return cursor.rowcount > 0


def save_maintenance_request(customer_name, phone, make, model, year,
                             city, service_type, preferred_date, notes):
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute("BEGIN IMMEDIATE")

        global_id = get_next_global_request_id(cursor)

        cursor.execute("""
            INSERT INTO maintenance_requests (
                global_request_id, customer_name, phone, make, model,
                year, city, service_type, preferred_date, notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            global_id, customer_name, phone, make, model,
            year, city, service_type, preferred_date, notes
        ))

    return True


def get_all_maintenance_requests():
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT * FROM maintenance_requests
            ORDER BY global_request_id DESC
        """)
        return [dict(row) for row in cursor.fetchall()]


def update_maintenance_request_status(request_id, status):
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute("""
            UPDATE maintenance_requests SET status = ? WHERE id = ?
        """, (status, request_id))
        return cursor.rowcount > 0
def delete_car(car_id):
    with get_connection() as connection:
        cursor = connection.cursor()

        cursor.execute(
            "DELETE FROM cars WHERE id = ?",
            (car_id,)
        )

        return cursor.rowcount > 0