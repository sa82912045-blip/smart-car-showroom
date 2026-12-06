import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

database_url = os.getenv("DATABASE_URL")

if not database_url:
    print("DATABASE_URL missing from .env")
else:
    try:
        with psycopg.connect(database_url) as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT version();")
                print("Neon connected successfully!")
                print(cursor.fetchone()[0])
    except Exception as error:
        print("Connection failed:", error)