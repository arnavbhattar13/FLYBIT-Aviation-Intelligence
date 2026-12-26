
import duckdb
from pathlib import Path


# ==========================================
# FLYBIT ADVANCED ANALYTICS ENGINE
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]
DB_FILE = BASE_DIR / "data" / "warehouse" / "flybit.duckdb"


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_connection():
    return duckdb.connect(str(DB_FILE), read_only=True)


# ==========================================
# 1. AIRLINE PERFORMANCE ANALYTICS
# ==========================================

def get_airline_performance():
    con = get_connection()

    try:
        query = """
            SELECT
                airline,
                COUNT(*) AS total_flights,

                COUNT(*) FILTER (
                    WHERE status = 'On Time'
                ) AS on_time_flights,

                COUNT(*) FILTER (
                    WHERE status = 'Delayed'
                ) AS delayed_flights,

                COUNT(*) FILTER (
                    WHERE status = 'Cancelled'
                ) AS cancelled_flights,

                ROUND(
                    100.0 * COUNT(*) FILTER (
                        WHERE status = 'On Time'
                    ) / NULLIF(COUNT(*), 0), 2
                ) AS on_time_rate,

                ROUND(
                    100.0 * COUNT(*) FILTER (
                        WHERE status = 'Delayed'
                    ) / NULLIF(COUNT(*), 0), 2
                ) AS delay_rate,

                ROUND(
                    AVG(delay_minutes) FILTER (
                        WHERE status = 'Delayed'
                    ), 2
                ) AS average_delay_minutes

            FROM flights
            GROUP BY airline
            ORDER BY on_time_rate DESC
        """

        return con.execute(query).df().to_dict(orient="records")

    finally:
        con.close()


# ==========================================
# 2. AIRPORT DISRUPTION ANALYTICS
# ==========================================

def get_airport_performance():
    con = get_connection()

    try:
        query = """
            SELECT
                departure_airport AS airport,
                COUNT(*) AS total_departures,

                COUNT(*) FILTER (
                    WHERE status = 'On Time'
                ) AS on_time_flights,

                COUNT(*) FILTER (
                    WHERE status = 'Delayed'
                ) AS delayed_flights,

                COUNT(*) FILTER (
                    WHERE status = 'Cancelled'
                ) AS cancelled_flights,

                ROUND(
                    100.0 * COUNT(*) FILTER (
                        WHERE status IN ('Delayed', 'Cancelled')
                    ) / NULLIF(COUNT(*), 0), 2
                ) AS disruption_rate,

                ROUND(
                    AVG(delay_minutes) FILTER (
                        WHERE status = 'Delayed'
                    ), 2
                ) AS average_delay_minutes

            FROM flights
            GROUP BY departure_airport
            ORDER BY disruption_rate DESC
        """

        return con.execute(query).df().to_dict(orient="records")

    finally:
        con.close()


# ==========================================
# 3. MONTHLY FLIGHT DELAY TRENDS
# ==========================================

def get_delay_trends():
    con = get_connection()

    try:
        query = """
            SELECT
                DATE_TRUNC(
                    'month',
                    scheduled_departure
                ) AS month,

                COUNT(*) AS total_flights,

                COUNT(*) FILTER (
                    WHERE status = 'Delayed'
                ) AS delayed_flights,

                COUNT(*) FILTER (
                    WHERE status = 'Cancelled'
                ) AS cancelled_flights,

                ROUND(
                    100.0 * COUNT(*) FILTER (
                        WHERE status IN ('Delayed', 'Cancelled')
                    ) / NULLIF(COUNT(*), 0), 2
                ) AS disruption_rate,

                ROUND(
                    AVG(delay_minutes) FILTER (
                        WHERE status = 'Delayed'
                    ), 2
                ) AS average_delay_minutes

            FROM flights

            GROUP BY DATE_TRUNC(
                'month',
                scheduled_departure
            )

            ORDER BY month
        """

        return con.execute(query).df().to_dict(orient="records")

    finally:
        con.close()


# ==========================================
# 4. DAILY DISRUPTION ANALYTICS
# ==========================================

def get_daily_disruption():
    con = get_connection()

    try:
        query = """
            SELECT
                DAYNAME(scheduled_departure) AS day_name,
                DAYOFWEEK(scheduled_departure) AS day_number,

                COUNT(*) AS total_flights,

                COUNT(*) FILTER (
                    WHERE status = 'Delayed'
                ) AS delayed_flights,

                COUNT(*) FILTER (
                    WHERE status = 'Cancelled'
                ) AS cancelled_flights,

                COUNT(*) FILTER (
                    WHERE status IN ('Delayed', 'Cancelled')
                ) AS total_disruptions,

                ROUND(
                    100.0 * COUNT(*) FILTER (
                        WHERE status IN ('Delayed', 'Cancelled')
                    ) / NULLIF(COUNT(*), 0), 2
                ) AS disruption_rate,

                ROUND(
                    AVG(delay_minutes) FILTER (
                        WHERE status = 'Delayed'
                    ), 2
                ) AS average_delay_minutes

            FROM flights

            GROUP BY
                DAYNAME(scheduled_departure),
                DAYOFWEEK(scheduled_departure)

            ORDER BY day_number
        """

        return con.execute(query).df().to_dict(orient="records")

    finally:
        con.close()


# ==========================================
# 5. FLIGHT ROUTE INTELLIGENCE
# ==========================================

def get_route_performance():
    con = get_connection()

    try:
        query = """
            SELECT
                departure_airport AS departure_airport,
                arrival_airport AS arrival_airport,

                departure_airport || ' → ' ||
                arrival_airport AS route,

                COUNT(*) AS total_flights,

                COUNT(*) FILTER (
                    WHERE status = 'On Time'
                ) AS on_time_flights,

                COUNT(*) FILTER (
                    WHERE status = 'Delayed'
                ) AS delayed_flights,

                COUNT(*) FILTER (
                    WHERE status = 'Cancelled'
                ) AS cancelled_flights,

                COUNT(*) FILTER (
                    WHERE status IN ('Delayed', 'Cancelled')
                ) AS total_disruptions,

                ROUND(
                    100.0 * COUNT(*) FILTER (
                        WHERE status IN ('Delayed', 'Cancelled')
                    ) / NULLIF(COUNT(*), 0), 2
                ) AS disruption_rate,

                ROUND(
                    AVG(delay_minutes) FILTER (
                        WHERE status = 'Delayed'
                    ), 2
                ) AS average_delay_minutes

            FROM flights

            GROUP BY
                departure_airport,
                arrival_airport

            ORDER BY total_flights DESC
        """

        return con.execute(query).df().to_dict(orient="records")

    finally:
        con.close()


# ==========================================
# 6. TOP 10 MOST DISRUPTED ROUTES
# ==========================================

def get_top_disrupted_routes(limit=10):
    con = get_connection()

    try:
        query = """
            SELECT
                departure_airport AS departure_airport,
                arrival_airport AS arrival_airport,

                departure_airport || ' → ' ||
                arrival_airport AS route,

                COUNT(*) AS total_flights,

                COUNT(*) FILTER (
                    WHERE status = 'Delayed'
                ) AS delayed_flights,

                COUNT(*) FILTER (
                    WHERE status = 'Cancelled'
                ) AS cancelled_flights,

                COUNT(*) FILTER (
                    WHERE status IN ('Delayed', 'Cancelled')
                ) AS total_disruptions,

                ROUND(
                    100.0 * COUNT(*) FILTER (
                        WHERE status IN ('Delayed', 'Cancelled')
                    ) / NULLIF(COUNT(*), 0), 2
                ) AS disruption_rate,

                ROUND(
                    AVG(delay_minutes) FILTER (
                        WHERE status = 'Delayed'
                    ), 2
                ) AS average_delay_minutes

            FROM flights

            GROUP BY
                departure_airport,
                arrival_airport

            ORDER BY
                disruption_rate DESC,
                total_flights DESC

            LIMIT ?
        """

        return con.execute(query, [limit]).df().to_dict(orient="records")

    finally:
        con.close()


# ==========================================
# MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    print("\n" + "=" * 65)
    print("          FLYBIT ADVANCED ANALYTICS ENGINE")
    print("=" * 65)

    # 1. AIRLINE PERFORMANCE

    print("\n========== 1. AIRLINE PERFORMANCE ==========\n")

    airlines = get_airline_performance()

    for airline in airlines:
        print(f"Airline: {airline['airline']}")
        print(f"Total Flights: {airline['total_flights']}")
        print(f"On-Time Rate: {airline['on_time_rate']}%")
        print(f"Delay Rate: {airline['delay_rate']}%")
        print(f"Delayed Flights: {airline['delayed_flights']}")
        print(f"Cancelled Flights: {airline['cancelled_flights']}")
        print(f"Average Delay: {airline['average_delay_minutes']} minutes")
        print("-" * 50)

    # 2. AIRPORT PERFORMANCE

    print("\n========== 2. AIRPORT DISRUPTION ANALYTICS ==========\n")

    airports = get_airport_performance()

    for airport in airports:
        print(f"Airport: {airport['airport']}")
        print(f"Total Departures: {airport['total_departures']}")
        print(f"Disruption Rate: {airport['disruption_rate']}%")
        print(f"Delayed Flights: {airport['delayed_flights']}")
        print(f"Cancelled Flights: {airport['cancelled_flights']}")
        print(f"Average Delay: {airport['average_delay_minutes']} minutes")
        print("-" * 50)

    # 3. MONTHLY DELAY TRENDS

    print("\n========== 3. MONTHLY FLIGHT DELAY TRENDS ==========\n")

    trends = get_delay_trends()

    for month in trends:
        print(f"Month: {month['month']}")
        print(f"Total Flights: {month['total_flights']}")
        print(f"Delayed Flights: {month['delayed_flights']}")
        print(f"Cancelled Flights: {month['cancelled_flights']}")
        print(f"Disruption Rate: {month['disruption_rate']}%")
        print(f"Average Delay: {month['average_delay_minutes']} minutes")
        print("-" * 50)

    # 4. DAILY DISRUPTION ANALYTICS

    print("\n========== 4. DAILY DISRUPTION ANALYTICS ==========\n")

    daily_results = get_daily_disruption()

    for day in daily_results:
        print(f"Day: {day['day_name']}")
        print(f"Total Flights: {day['total_flights']}")
        print(f"Delayed Flights: {day['delayed_flights']}")
        print(f"Cancelled Flights: {day['cancelled_flights']}")
        print(f"Total Disruptions: {day['total_disruptions']}")
        print(f"Disruption Rate: {day['disruption_rate']}%")
        print(f"Average Delay: {day['average_delay_minutes']} minutes")
        print("-" * 50)

    # 5. ROUTE PERFORMANCE

    print("\n========== 5. TOP 10 BUSIEST FLIGHT ROUTES ==========\n")

    routes = get_route_performance()

    for route in routes[:10]:
        print(f"Route: {route['route']}")
        print(f"Total Flights: {route['total_flights']}")
        print(f"Disruption Rate: {route['disruption_rate']}%")
        print(f"Delayed Flights: {route['delayed_flights']}")
        print(f"Cancelled Flights: {route['cancelled_flights']}")
        print(f"Average Delay: {route['average_delay_minutes']} minutes")
        print("-" * 50)

    # 6. MOST DISRUPTED ROUTES

    print("\n========== 6. TOP 10 MOST DISRUPTED ROUTES ==========\n")

    disrupted_routes = get_top_disrupted_routes()

    for route in disrupted_routes:
        print(f"Route: {route['route']}")
        print(f"Total Flights: {route['total_flights']}")
        print(f"Disruption Rate: {route['disruption_rate']}%")
        print(f"Total Disruptions: {route['total_disruptions']}")
        print(f"Delayed Flights: {route['delayed_flights']}")
        print(f"Cancelled Flights: {route['cancelled_flights']}")
        print(f"Average Delay: {route['average_delay_minutes']} minutes")
        print("-" * 50)

    print("\n" + "=" * 65)
    print("     FLYBIT ADVANCED ANALYTICS COMPLETED SUCCESSFULLY!")
    print("=" * 65)
