
import duckdb
from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parents[1]
DB_FILE = BASE_DIR / "data" / "warehouse" / "flybit.duckdb"


def get_connection():
    return duckdb.connect(str(DB_FILE), read_only=True)


def get_disruption_alerts():
    con = get_connection()
    alerts = []

    try:
        # 1. Critical alerts: flights delayed by 120+ minutes
        severe_flights = con.execute("""
            SELECT
                flight_number,
                airline,
                departure_airport,
                arrival_airport,
                delay_minutes
            FROM flights
            WHERE status = 'Delayed'
              AND delay_minutes >= 120
            ORDER BY delay_minutes DESC
            LIMIT 20
        """).fetchall()

        for flight in severe_flights:
            alerts.append({
                "type": "severe_delay",
                "severity": "critical",
                "title": "Severe Flight Delay",
                "message": (
                    f"{flight[0]} operated by {flight[1]} "
                    f"from {flight[2]} to {flight[3]} "
                    f"is delayed by {flight[4]} minutes."
                ),
                "airline": flight[1],
                "airport": flight[2],
                "delay_minutes": flight[4]
            })

        # 2. Warning alerts: airlines with delay rates above 53%
        airline_results = con.execute("""
            SELECT
                airline,
                COUNT(*) AS total_flights,
                SUM(CASE WHEN status = 'Delayed' THEN 1 ELSE 0 END)
                    AS delayed_flights
            FROM flights
            GROUP BY airline
            HAVING COUNT(*) >= 100
            ORDER BY delayed_flights * 100.0 / COUNT(*) DESC
        """).fetchall()

        for row in airline_results:
            airline, total, delayed = row
            delay_rate = (delayed / total) * 100

            if delay_rate >= 53:
                alerts.append({
                    "type": "airline_delay",
                    "severity": "warning",
                    "title": "High Airline Delay Rate",
                    "message": (
                        f"{airline} has a delay rate of "
                        f"{delay_rate:.2f}% "
                        f"({delayed} delayed flights out of {total})."
                    ),
                    "airline": airline,
                    "delay_rate": round(delay_rate, 2),
                    "total_flights": total,
                    "delayed_flights": delayed
                })

        # 3. Warning alerts: airports with disruption rates above 55%
        airport_results = con.execute("""
            SELECT
                departure_airport,
                COUNT(*) AS total_flights,
                SUM(
                    CASE
                        WHEN status IN ('Delayed', 'Cancelled') THEN 1
                        ELSE 0
                    END
                ) AS disrupted_flights
            FROM flights
            GROUP BY departure_airport
            HAVING COUNT(*) >= 100
            ORDER BY disrupted_flights * 100.0 / COUNT(*) DESC
        """).fetchall()

        for row in airport_results:
            airport, total, disrupted = row
            disruption_rate = (disrupted / total) * 100

            if disruption_rate >= 55:
                alerts.append({
                    "type": "airport_disruption",
                    "severity": "warning",
                    "title": "High Airport Disruption",
                    "message": (
                        f"{airport} has a disruption rate of "
                        f"{disruption_rate:.2f}% "
                        f"({disrupted} disrupted flights out of {total})."
                    ),
                    "airport": airport,
                    "disruption_rate": round(disruption_rate, 2),
                    "total_flights": total,
                    "disrupted_flights": disrupted
                })

        # 4. Information alert: cancellation summary
        cancellation = con.execute("""
            SELECT
                COUNT(*) AS total_flights,
                SUM(CASE WHEN status = 'Cancelled' THEN 1 ELSE 0 END)
                    AS cancelled_flights
            FROM flights
        """).fetchone()

        total_flights = cancellation[0] or 0
        cancelled_flights = cancellation[1] or 0

        if cancelled_flights > 0 and total_flights > 0:
            cancellation_rate = (
                cancelled_flights / total_flights
            ) * 100

            alerts.append({
                "type": "cancellation_summary",
                "severity": "info",
                "title": "Flight Cancellation Summary",
                "message": (
                    f"{cancelled_flights} out of {total_flights} "
                    f"flights are cancelled "
                    f"({cancellation_rate:.2f}%)."
                ),
                "cancelled_flights": cancelled_flights,
                "total_flights": total_flights,
                "cancellation_rate": round(cancellation_rate, 2)
            })

        severity_order = {
            "critical": 0,
            "warning": 1,
            "info": 2
        }

        alerts.sort(
            key=lambda alert: severity_order.get(
                alert["severity"], 3
            )
        )

        return {
            "status": "success",
            "generated_at": datetime.now().astimezone().isoformat(
                timespec="seconds"
            ),
            "total_alerts": len(alerts),
            "critical_alerts": sum(
                1 for alert in alerts
                if alert["severity"] == "critical"
            ),
            "warning_alerts": sum(
                1 for alert in alerts
                if alert["severity"] == "warning"
            ),
            "info_alerts": sum(
                1 for alert in alerts
                if alert["severity"] == "info"
            ),
            "alerts": alerts
        }

    finally:
        con.close()
