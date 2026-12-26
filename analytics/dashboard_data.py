
import duckdb
from pathlib import Path
from datetime import date, datetime


# ==========================================
# FLYBIT DATABASE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]
DB_FILE = BASE_DIR / "data" / "warehouse" / "flybit.duckdb"


def get_connection():
    return duckdb.connect(str(DB_FILE), read_only=True)


# ==========================================
# HELPER: JSON-SAFE CONVERSION
# ==========================================

def make_json_safe(record):

    if record is None:
        return None

    for key, value in record.items():

        if isinstance(value, (datetime, date)):
            record[key] = value.isoformat()

        elif hasattr(value, "item"):
            record[key] = value.item()

    return record


# ==========================================
# 1. MAIN DASHBOARD DATA
# ==========================================

def get_dashboard_data():

    con = get_connection()

    try:

        summary_row = con.execute("""
            SELECT
                COUNT(*) AS total_flights,
                COUNT(*) FILTER (
                    WHERE status = 'Delayed'
                ) AS delayed_flights,
                COUNT(*) FILTER (
                    WHERE status = 'Cancelled'
                ) AS cancelled_flights,
                COUNT(*) FILTER (
                    WHERE status = 'On Time'
                ) AS on_time_flights
            FROM flights
        """).fetchone()

        total_flights = summary_row[0] or 0
        delayed_flights = summary_row[1] or 0
        cancelled_flights = summary_row[2] or 0
        on_time_flights = summary_row[3] or 0

        on_time_rate = (
            round((on_time_flights / total_flights) * 100, 2)
            if total_flights else 0
        )

        summary = {
            "total_flights": total_flights,
            "delayed_flights": delayed_flights,
            "cancelled_flights": cancelled_flights,
            "on_time_flights": on_time_flights,
            "on_time_rate": on_time_rate
        }

        airlines = con.execute("""
            SELECT
                airline,
                COUNT(*) FILTER (
                    WHERE status = 'Delayed'
                ) AS delayed,
                COUNT(*) AS total_flights
            FROM flights
            GROUP BY airline
            ORDER BY delayed DESC
        """).fetchdf().to_dict(orient="records")

        airports = con.execute("""
            SELECT
                departure_airport AS airport,
                COUNT(*) FILTER (
                    WHERE status = 'Cancelled'
                ) AS cancelled,
                COUNT(*) AS total_flights
            FROM flights
            GROUP BY departure_airport
            ORDER BY cancelled DESC
        """).fetchdf().to_dict(orient="records")

        reasons = con.execute("""
            SELECT
                disruption_reason AS reason,
                COUNT(*) AS total
            FROM flights
            WHERE status IN ('Delayed', 'Cancelled')
            GROUP BY disruption_reason
            ORDER BY total DESC
        """).fetchdf().to_dict(orient="records")

        return {
            "summary": summary,
            "airlines": airlines,
            "airports": airports,
            "reasons": reasons
        }

    finally:
        con.close()


# ==========================================
# 2. FLIGHT EXPLORER
# ==========================================

def get_flights_page(
    page=1,
    per_page=100,
    search="",
    status="all",
    airline="all",
    airport="all",
    departure_airport="all",
    arrival_airport="all",
    date_from="",
    date_to="",
    sort_by="scheduled_departure",
    sort_order="desc"
):

    page = max(1, int(page))
    per_page = min(100, max(1, int(per_page)))
    offset = (page - 1) * per_page

    allowed_sort_columns = {
        "scheduled_departure": "scheduled_departure",
        "delay_minutes": "delay_minutes",
        "flight_number": "flight_number",
        "airline": "airline",
        "status": "status"
    }

    sort_column = allowed_sort_columns.get(
        sort_by,
        "scheduled_departure"
    )

    sort_direction = (
        "ASC" if str(sort_order).lower() == "asc" else "DESC"
    )

    con = get_connection()

    try:

        conditions = []
        params = []

        if search.strip():

            keyword = f"%{search.strip().lower()}%"

            conditions.append("""
                (
                    LOWER(flight_number) LIKE ?
                    OR LOWER(airline) LIKE ?
                    OR LOWER(departure_airport) LIKE ?
                    OR LOWER(arrival_airport) LIKE ?
                )
            """)

            params.extend([keyword] * 4)

        if status != "all":
            conditions.append("status = ?")
            params.append(status)

        if airline != "all":
            conditions.append("airline = ?")
            params.append(airline)

        if airport != "all":

            conditions.append("""
                (
                    departure_airport = ?
                    OR arrival_airport = ?
                )
            """)

            params.extend([airport, airport])

        if departure_airport != "all":
            conditions.append("departure_airport = ?")
            params.append(departure_airport)

        if arrival_airport != "all":
            conditions.append("arrival_airport = ?")
            params.append(arrival_airport)

        if date_from:
            conditions.append(
                "CAST(scheduled_departure AS DATE) >= ?"
            )
            params.append(date_from)

        if date_to:
            conditions.append(
                "CAST(scheduled_departure AS DATE) <= ?"
            )
            params.append(date_to)

        where_clause = ""

        if conditions:
            where_clause = "WHERE " + " AND ".join(conditions)

        total = con.execute(
            f"""
            SELECT COUNT(*)
            FROM flights
            {where_clause}
            """,
            params
        ).fetchone()[0]

        flights = con.execute(
            f"""
            SELECT
                flight_id,
                flight_number,
                airline,
                departure_airport,
                departure_city,
                departure_country,
                arrival_airport,
                arrival_city,
                arrival_country,
                scheduled_departure,
                actual_departure,
                delay_minutes,
                status,
                disruption_reason
            FROM flights
            {where_clause}
            ORDER BY {sort_column} {sort_direction} NULLS LAST
            LIMIT ? OFFSET ?
            """,
            params + [per_page, offset]
        ).fetchdf().to_dict(orient="records")

        flights = [
            make_json_safe(flight)
            for flight in flights
        ]

        total_pages = (
            (total + per_page - 1) // per_page
            if total > 0 else 0
        )

        return {
            "flights": flights,
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": total_pages
        }

    finally:
        con.close()


# ==========================================
# 3. FLIGHT FILTER OPTIONS
# ==========================================

def get_flight_filter_options():

    con = get_connection()

    try:

        airlines = con.execute("""
            SELECT DISTINCT airline
            FROM flights
            WHERE airline IS NOT NULL
            ORDER BY airline
        """).fetchdf()["airline"].tolist()

        departure_airports = con.execute("""
            SELECT DISTINCT departure_airport
            FROM flights
            WHERE departure_airport IS NOT NULL
            ORDER BY departure_airport
        """).fetchdf()["departure_airport"].tolist()

        arrival_airports = con.execute("""
            SELECT DISTINCT arrival_airport
            FROM flights
            WHERE arrival_airport IS NOT NULL
            ORDER BY arrival_airport
        """).fetchdf()["arrival_airport"].tolist()

        return {
            "airlines": airlines,
            "departure_airports": departure_airports,
            "arrival_airports": arrival_airports
        }

    finally:
        con.close()


# ==========================================
# 4. FLIGHT DETAIL INTELLIGENCE
# ==========================================

def get_flight_details(flight_id):

    con = get_connection()

    try:

        result = con.execute("""
            SELECT *
            FROM flights
            WHERE CAST(flight_id AS VARCHAR) = ?
            LIMIT 1
        """, [str(flight_id)]).fetchone()

        if result is None:
            return None

        columns = [
            column[0]
            for column in con.description
        ]

        flight = dict(zip(columns, result))

        return make_json_safe(flight)

    finally:
        con.close()
