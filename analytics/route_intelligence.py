
from analytics.dashboard_data import get_connection


def safe_float(value):
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


def calculate_reliability(disruption_rate):
    """
    Experimental route reliability score.
    Higher score means lower historical disruption.
    """
    return round(max(0, min(100, 100 - disruption_rate)), 2)


def get_route_intelligence():
    connection = None

    try:
        connection = get_connection()

        query = """
            SELECT
                departure_airport,
                departure_city,
                departure_country,
                arrival_airport,
                arrival_city,
                arrival_country,

                COUNT(*) AS total_flights,

                SUM(
                    CASE
                        WHEN LOWER(status) = 'delayed'
                        THEN 1 ELSE 0
                    END
                ) AS delayed_flights,

                SUM(
                    CASE
                        WHEN LOWER(status) = 'cancelled'
                        THEN 1 ELSE 0
                    END
                ) AS cancelled_flights,

                SUM(
                    CASE
                        WHEN LOWER(status) IN ('delayed', 'cancelled')
                        THEN 1 ELSE 0
                    END
                ) AS disrupted_flights,

                ROUND(AVG(delay_minutes), 2) AS average_delay,

                ROUND(
                    100.0 * SUM(
                        CASE
                            WHEN LOWER(status) IN ('delayed', 'cancelled')
                            THEN 1 ELSE 0
                        END
                    ) / NULLIF(COUNT(*), 0),
                    2
                ) AS disruption_rate

            FROM flights

            GROUP BY
                departure_airport,
                departure_city,
                departure_country,
                arrival_airport,
                arrival_city,
                arrival_country

            ORDER BY total_flights DESC
        """

        rows = connection.execute(query).fetchall()

        routes = []

        for row in rows:
            route = {
                "departure_airport": row[0],
                "departure_city": row[1],
                "departure_country": row[2],
                "arrival_airport": row[3],
                "arrival_city": row[4],
                "arrival_country": row[5],
                "total_flights": int(row[6] or 0),
                "delayed_flights": int(row[7] or 0),
                "cancelled_flights": int(row[8] or 0),
                "disrupted_flights": int(row[9] or 0),
                "average_delay": round(safe_float(row[10]), 2),
                "disruption_rate": round(safe_float(row[11]), 2)
            }

            route["reliability_score"] = calculate_reliability(
                route["disruption_rate"]
            )

            if route["disruption_rate"] >= 60:
                route["risk_level"] = "High"
            elif route["disruption_rate"] >= 40:
                route["risk_level"] = "Medium"
            else:
                route["risk_level"] = "Low"

            route["route"] = (
                f"{route['departure_airport']} → "
                f"{route['arrival_airport']}"
            )

            routes.append(route)

        if not routes:
            return {
                "status": "error",
                "message": "No route records found."
            }

        total_flights = sum(
            route["total_flights"] for route in routes
        )

        total_disrupted = sum(
            route["disrupted_flights"] for route in routes
        )

        average_disruption = (
            100 * total_disrupted / total_flights
            if total_flights else 0
        )

        highest_risk = sorted(
            routes,
            key=lambda x: x["disruption_rate"],
            reverse=True
        )

        safest_routes = sorted(
            routes,
            key=lambda x: x["reliability_score"],
            reverse=True
        )

        busiest_routes = sorted(
            routes,
            key=lambda x: x["total_flights"],
            reverse=True
        )

        return {
            "status": "success",
            "engine": "FLYBIT Route Intelligence Engine",
            "data_type": "Historical simulated flight data",

            "summary": {
                "total_routes": len(routes),
                "total_flights": total_flights,
                "total_disrupted_flights": total_disrupted,
                "average_disruption_rate": round(
                    average_disruption, 2
                ),
                "average_route_reliability": round(
                    sum(r["reliability_score"] for r in routes)
                    / len(routes), 2
                )
            },

            "highest_risk_routes": highest_risk[:10],
            "safest_routes": safest_routes[:10],
            "busiest_routes": busiest_routes[:10],

            "all_routes": routes,

            "disclaimer": (
                "Route intelligence is calculated from historical "
                "simulated flight records. Reliability and risk scores "
                "are experimental indicators, not live aviation "
                "conditions or safety assessments."
            )
        }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error)
        }

    finally:
        if connection is not None:
            connection.close()
