
import duckdb
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DB_FILE = BASE_DIR / "data" / "warehouse" / "flybit.duckdb"

con = duckdb.connect(str(DB_FILE), read_only=True)

print("\n========== FLYBIT ANALYTICS ENGINE ==========\n")

# 1. Airline delay performance
print("1. AIRLINE DELAY PERFORMANCE")

print(con.execute("""
    SELECT
        airline,
        COUNT(*) AS total_flights,
        SUM(CASE WHEN status = 'Delayed' THEN 1 ELSE 0 END) AS delayed_flights,
        ROUND(AVG(delay_minutes), 2) AS avg_delay_minutes
    FROM flights
    GROUP BY airline
    ORDER BY delayed_flights DESC
""").fetchdf().to_string(index=False))

# 2. Airport cancellation performance
print("\n2. AIRPORT CANCELLATIONS")

print(con.execute("""
    SELECT
        departure_airport AS airport,
        COUNT(*) AS total_departures,
        SUM(CASE WHEN status = 'Cancelled' THEN 1 ELSE 0 END) AS cancellations
    FROM flights
    GROUP BY departure_airport
    ORDER BY cancellations DESC
""").fetchdf().to_string(index=False))

# 3. Average delay
print("\n3. OVERALL AVERAGE DELAY")

print(con.execute("""
    SELECT ROUND(AVG(delay_minutes), 2) AS average_delay_minutes
    FROM flights
    WHERE status = 'Delayed'
""").fetchdf().to_string(index=False))

# 4. Disruption reasons
print("\n4. DISRUPTION REASONS")

print(con.execute("""
    SELECT
        disruption_reason,
        COUNT(*) AS total
    FROM flights
    WHERE status IN ('Delayed', 'Cancelled')
    GROUP BY disruption_reason
    ORDER BY total DESC
""").fetchdf().to_string(index=False))

# 5. Country performance
print("\n5. DEPARTURE COUNTRY PERFORMANCE")

print(con.execute("""
    SELECT
        departure_country AS country,
        COUNT(*) AS total_flights,
        SUM(CASE WHEN status = 'Delayed' THEN 1 ELSE 0 END) AS delayed_flights
    FROM flights
    GROUP BY departure_country
    ORDER BY delayed_flights DESC
""").fetchdf().to_string(index=False))

con.close()

print("\n========== ANALYTICS COMPLETED ==========")
