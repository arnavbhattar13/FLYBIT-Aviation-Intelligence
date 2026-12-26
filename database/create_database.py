
import duckdb
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

CSV_FILE = BASE_DIR / "data" / "raw" / "flights.csv"
DB_FILE = BASE_DIR / "data" / "warehouse" / "flybit.duckdb"

DB_FILE.parent.mkdir(parents=True, exist_ok=True)

if not CSV_FILE.exists():
    raise FileNotFoundError(f"CSV file not found: {CSV_FILE}")

connection = duckdb.connect(str(DB_FILE))

connection.execute("""
    CREATE OR REPLACE TABLE flights AS
    SELECT *
    FROM read_csv_auto(?)
""", [str(CSV_FILE)])

total = connection.execute(
    "SELECT COUNT(*) FROM flights"
).fetchone()[0]

print("FLYBIT database created successfully!")
print("Total flight records:", total)
print("Database location:", DB_FILE)

print("\nFlight status summary:")

result = connection.execute("""
    SELECT status, COUNT(*) AS total
    FROM flights
    GROUP BY status
    ORDER BY total DESC
""").fetchdf()

print(result)

connection.close()
