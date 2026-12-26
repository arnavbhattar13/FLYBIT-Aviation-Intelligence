
from analytics.dashboard_data import get_connection


def calculate_flight_risk(flight_id):

    con = get_connection()

    try:
        # 1. Fetch flight details
        flight_result = con.execute("""
            SELECT *
            FROM flights
            WHERE CAST(flight_id AS VARCHAR) = ?
            LIMIT 1
        """, [str(flight_id)]).fetchone()

        if flight_result is None:
            return None

        columns = [column[0] for column in con.description]
        flight = dict(zip(columns, flight_result))

        airline = flight["airline"]
        departure_airport = flight["departure_airport"]
        arrival_airport = flight["arrival_airport"]

        # 2. Airline historical disruption rate
        airline_stats = con.execute("""
            SELECT
                COUNT(*) AS total,
                SUM(CASE WHEN status IN ('Delayed', 'Cancelled')
                    THEN 1 ELSE 0 END) AS disrupted,
                AVG(CASE WHEN delay_minutes > 0
                    THEN delay_minutes ELSE 0 END) AS avg_delay
            FROM flights
            WHERE airline = ?
        """, [airline]).fetchone()

        # 3. Departure airport disruption rate
        departure_stats = con.execute("""
            SELECT
                COUNT(*) AS total,
                SUM(CASE WHEN status IN ('Delayed', 'Cancelled')
                    THEN 1 ELSE 0 END) AS disrupted
            FROM flights
            WHERE departure_airport = ?
        """, [departure_airport]).fetchone()

        # 4. Arrival airport disruption rate
        arrival_stats = con.execute("""
            SELECT
                COUNT(*) AS total,
                SUM(CASE WHEN status IN ('Delayed', 'Cancelled')
                    THEN 1 ELSE 0 END) AS disrupted
            FROM flights
            WHERE arrival_airport = ?
        """, [arrival_airport]).fetchone()

        def disruption_rate(stats):
            total = stats[0] or 0
            disrupted = stats[1] or 0

            if total == 0:
                return 0

            return (disrupted / total) * 100

        airline_rate = disruption_rate(airline_stats)
        departure_rate = disruption_rate(departure_stats)
        arrival_rate = disruption_rate(arrival_stats)

        average_delay = float(airline_stats[2] or 0)

        # 5. Calculate weighted risk score
        delay_severity = min((average_delay / 60) * 100, 100)

        risk_score = (
            airline_rate * 0.35
            + departure_rate * 0.25
            + arrival_rate * 0.20
            + delay_severity * 0.20
        )

        risk_score = round(max(0, min(risk_score, 100)), 2)

        # 6. Classify risk
        if risk_score < 30:
            risk_level = "Low"
        elif risk_score < 60:
            risk_level = "Medium"
        else:
            risk_level = "High"

        # 7. Generate explanations
        factors = [
            {
                "factor": "Airline disruption history",
                "value": round(airline_rate, 2),
                "weight": "35%"
            },
            {
                "factor": "Departure airport disruption history",
                "value": round(departure_rate, 2),
                "weight": "25%"
            },
            {
                "factor": "Arrival airport disruption history",
                "value": round(arrival_rate, 2),
                "weight": "20%"
            },
            {
                "factor": "Average airline delay severity",
                "value": round(delay_severity, 2),
                "weight": "20%"
            }
        ]

        return {
            "flight_id": flight["flight_id"],
            "flight_number": flight["flight_number"],
            "airline": airline,
            "departure_airport": departure_airport,
            "arrival_airport": arrival_airport,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "historical_metrics": {
                "airline_disruption_rate": round(airline_rate, 2),
                "departure_airport_disruption_rate": round(
                    departure_rate, 2
                ),
                "arrival_airport_disruption_rate": round(
                    arrival_rate, 2
                ),
                "average_airline_delay_minutes": round(
                    average_delay, 2
                )
            },
            "risk_factors": factors,
            "model_type": "Historical weighted risk model"
        }

    finally:
        con.close()
