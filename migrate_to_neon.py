import sqlite3
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(".env").resolve())

from database.db_postgres import get_connection

tables = [
    "cars",
    "selling_requests",
    "inspection_requests",
    "maintenance_requests"
]

source = sqlite3.connect("database/cars.db")
source.row_factory = sqlite3.Row

try:
    with get_connection() as target:
        with target.cursor() as cursor:

            # Never mix a migration with existing destination data.
            for table in tables:
                cursor.execute(f"SELECT COUNT(*) AS total FROM {table}")
                count = cursor.fetchone()["total"]
                if count:
                    raise RuntimeError(
                        f"{table} already contains {count} records. Migration stopped."
                    )

            for table in tables:
                source_cursor = source.execute(f"SELECT * FROM {table}")
                columns = [item[0] for item in source_cursor.description]
                column_sql = ", ".join(columns)
                copied = 0

                with cursor.copy(
                    f"COPY {table} ({column_sql}) FROM STDIN"
                ) as copy:
                    while True:
                        rows = source_cursor.fetchmany(1000)
                        if not rows:
                            break

                        for row in rows:
                            values = list(row)

                            if "created_at" in columns:
                                index = columns.index("created_at")
                                value = values[index]
                                if isinstance(value, str) and value:
                                    values[index] = datetime.fromisoformat(value)

                            copy.write_row(values)
                            copied += 1

                        print(f"{table}: {copied} records transferred", flush=True)

                print(f"{table}: complete ({copied})", flush=True)

            sequence = source.execute(
                "SELECT id, next_id FROM request_sequence WHERE id = 1"
            ).fetchone()

            if sequence is None:
                raise RuntimeError("SQLite request_sequence record is missing.")

            cursor.execute("""
                INSERT INTO request_sequence (id, next_id)
                VALUES (%s, %s)
                ON CONFLICT (id)
                DO UPDATE SET next_id = EXCLUDED.next_id
            """, (sequence["id"], sequence["next_id"]))

            for table in tables:
                cursor.execute(f"""
                    SELECT setval(
                        pg_get_serial_sequence('{table}', 'id'),
                        COALESCE((SELECT MAX(id) FROM {table}), 1),
                        EXISTS(SELECT 1 FROM {table})
                    )
                """)

    print("Migration completed successfully!", flush=True)
    print("Next global request ID:", sequence["next_id"], flush=True)

finally:
    source.close()
