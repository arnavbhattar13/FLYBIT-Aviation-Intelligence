
import duckdb
from pathlib import Path


# ==========================================
# FLYBIT WEATHER INTELLIGENCE
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]
DB_FILE = BASE_DIR / "data" / "warehouse" / "flybit.duckdb"


def get_connection():
    return duckdb.connect(str(DB_FILE), read_only=True)


# ==========================================
# 1. WEATHER-RELATED DISRUPTIONS
# ==========================================

def get_weather_disruptions():

    con = get_connection()

    try:
        query = """
            SELECT
                COUNT(*) AS weather_disruptions,
                COUNT(DISTINCT airline) AS affected_airlines,
                COUNT(DISTINCT departure_airport) AS affected_airports,

                ROUND(
                    AVG(delay_minutes), 2
                ) AS average_delay_minutes

            FROM flights

            WHERE LOWER(disruption_reason) LIKE '%weather%'
        """

        return con.execute(query).df().to_dict(orient="records")[0]

    finally:
        con.close()


# ==========================================
# 2. WEATHER DISRUPTIONS BY AIRPORT
# ==========================================

def get_weather_by_airport():

    con = get_connection()

    try:
        query = """
            SELECT
                departure_airport AS airport,
                COUNT(*) AS weather_disruptions,

                ROUND(
                    AVG(delay_minutes), 2
                ) AS average_delay_minutes

            FROM flights

            WHERE LOWER(disruption_reason) LIKE '%weather%'

            GROUP BY departure_airport

            ORDER BY weather_disruptions DESC
        """

        return con.execute(query).df().to_dict(orient="records")

    finally:
        con.close()


# ==========================================
# 3. WEATHER DISRUPTIONS BY AIRLINE
# ==========================================

def get_weather_by_airline():

    con = get_connection()

    try:
        query = """
            SELECT
                airline,
                COUNT(*) AS weather_disruptions,

                ROUND(
                    AVG(delay_minutes), 2
                ) AS average_delay_minutes

            FROM flights

            WHERE LOWER(disruption_reason) LIKE '%weather%'

            GROUP BY airline

            ORDER BY weather_disruptions DESC
        """

        return con.execute(query).df().to_dict(orient="records")

    finally:
        con.close()


# ==========================================
# 4. MONTHLY WEATHER DISRUPTION TRENDS
# ==========================================

def get_monthly_weather_trends():

    con = get_connection()

    try:
        query = """
            SELECT
                STRFTIME(
                    scheduled_departure, '%B'
                ) AS month,

                MONTH(scheduled_departure) AS month_number,

                COUNT(*) AS weather_disruptions

            FROM flights

            WHERE LOWER(disruption_reason) LIKE '%weather%'

            GROUP BY
                STRFTIME(scheduled_departure, '%B'),
                MONTH(scheduled_departure)

            ORDER BY month_number
        """

        return con.execute(query).df().to_dict(orient="records")

    finally:
        con.close()


# ==========================================
# MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    print("\n" + "=" * 60)
    print("       FLYBIT WEATHER INTELLIGENCE ENGINE")
    print("=" * 60)

    summary = get_weather_disruptions()

    print("\n========== WEATHER SUMMARY ==========\n")

    print(f"Weather Disruptions: {summary['weather_disruptions']}")
    print(f"Affected Airlines: {summary['affected_airlines']}")
    print(f"Affected Airports: {summary['affected_airports']}")
    print(f"Average Delay: {summary['average_delay_minutes']} minutes")

    print("\n========== AIRPORT ANALYSIS ==========\n")

    for airport in get_weather_by_airport():
        print(
            f"{airport['airport']}: "
            f"{airport['weather_disruptions']} disruptions | "
            f"Average Delay: {airport['average_delay_minutes']} minutes"
        )

    print("\n========== AIRLINE ANALYSIS ==========\n")

    for airline in get_weather_by_airline():
        print(
            f"{airline['airline']}: "
            f"{airline['weather_disruptions']} disruptions | "
            f"Average Delay: {airline['average_delay_minutes']} minutes"
        )

    print("\n========== MONTHLY WEATHER TRENDS ==========\n")

    for month in get_monthly_weather_trends():
        print(
            f"{month['month']}: "
            f"{month['weather_disruptions']} disruptions"
        )

    print("\n" + "=" * 60)
    print("  WEATHER INTELLIGENCE COMPLETED SUCCESSFULLY!")
    print("=" * 60)
