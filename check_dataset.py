import sqlite3
from pathlib import Path

db_path = Path("database/cars.db")

connection = sqlite3.connect(db_path)
cursor = connection.cursor()

print("Total cars:")
print(cursor.execute(
    "SELECT COUNT(*) FROM cars"
).fetchone()[0])

print("\nHistorical / Demo cars:")
print(cursor.execute("""
    SELECT COUNT(*) FROM cars
    WHERE listing_status = 'Historical / Demo'
""").fetchone()[0])

print("\nCars by city:")
for row in cursor.execute("""
    SELECT city, COUNT(*)
    FROM cars
    GROUP BY city
    ORDER BY COUNT(*) DESC
    LIMIT 15
"""):
    print(row)

print("\nSample imported cars:")
for row in cursor.execute("""
    SELECT make, model, year, price_lakh,
           city, seller_location, listing_status
    FROM cars
    WHERE source = 'OLX historical dataset'
    LIMIT 5
"""):
    print(row)

connection.close()