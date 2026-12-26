
from analytics.dashboard_data import get_connection


def classify_risk(score):
    if score < 30:
        return "Low"
    elif score < 60:
        return "Medium"
    return "High"


def calculate_risk_score(
    airline_rate,
    departure_rate,
    arrival_rate,
    average_delay
):
    delay_severity = min((average_delay / 60) * 100, 100)

    score = (
        airline_rate * 0.35
        + departure_rate * 0.25
        + arrival_rate * 0.20
        + delay_severity * 0.20
    )

    return round(max(0, min(score, 100)), 2)


def get_risk_analytics():

    con = get_connection()

    try:

        # 1. Calculate historical airline metrics
        airline_rows = con.execute("""
            SELECT
                airline,
                COUNT(*) AS total_flights,
                SUM(
                    CASE WHEN status IN ('Delayed', 'Cancelled')
                    THEN 1 ELSE 0 END
                ) AS disrupted_flights,
                AVG(
                    CASE WHEN delay_minutes > 0
                    THEN delay_minutes ELSE 0 END
                ) AS average_delay
            FROM flights
            GROUP BY airline
        """).fetchall()

        airline_metrics = {}

        for row in airline_rows:

            airline = row[0]
            total = row[1] or 0
            disrupted = row[2] or 0
            average_delay = float(row[3] or 0)

            rate = (disrupted / total * 100) if total else 0

            airline_metrics[airline] = {
                "total_flights": total,
                "disrupted_flights": disrupted,
                "disruption_rate": round(rate, 2),
                "average_delay": average_delay
            }

        # 2. Calculate departure airport metrics
        departure_rows = con.execute("""
            SELECT
                departure_airport,
                COUNT(*) AS total,
                SUM(
                    CASE WHEN status IN ('Delayed', 'Cancelled')
                    THEN 1 ELSE 0 END
                ) AS disrupted
            FROM flights
            GROUP BY departure_airport
        """).fetchall()

        departure_metrics = {}

        for row in departure_rows:

            total = row[1] or 0
            disrupted = row[2] or 0

            rate = (disrupted / total * 100) if total else 0

            departure_metrics[row[0]] = round(rate, 2)

        # 3. Calculate arrival airport metrics
        arrival_rows = con.execute("""
            SELECT
                arrival_airport,
                COUNT(*) AS total,
                SUM(
                    CASE WHEN status IN ('Delayed', 'Cancelled')
                    THEN 1 ELSE 0 END
                ) AS disrupted
            FROM flights
            GROUP BY arrival_airport
        """).fetchall()

        arrival_metrics = {}

        for row in arrival_rows:

            total = row[1] or 0
            disrupted = row[2] or 0

            rate = (disrupted / total * 100) if total else 0

            arrival_metrics[row[0]] = round(rate, 2)

        # 4. Score every flight
        flight_rows = con.execute("""
            SELECT
                flight_id,
                flight_number,
                airline,
                departure_airport,
                arrival_airport,
                status,
                delay_minutes
            FROM flights
        """).fetchall()

        scored_flights = []

        for row in flight_rows:

            (
                flight_id,
                flight_number,
                airline,
                departure_airport,
                arrival_airport,
                status,
                delay_minutes
            ) = row

            airline_data = airline_metrics.get(airline, {})

            airline_rate = airline_data.get(
                "disruption_rate", 0
            )

            average_delay = airline_data.get(
                "average_delay", 0
            )

            departure_rate = departure_metrics.get(
                departure_airport, 0
            )

            arrival_rate = arrival_metrics.get(
                arrival_airport, 0
            )

            score = calculate_risk_score(
                airline_rate,
                departure_rate,
                arrival_rate,
                average_delay
            )

            scored_flights.append({
                "flight_id": flight_id,
                "flight_number": flight_number,
                "airline": airline,
                "departure_airport": departure_airport,
                "arrival_airport": arrival_airport,
                "status": status,
                "delay_minutes": delay_minutes,
                "risk_score": score,
                "risk_level": classify_risk(score)
            })

        # 5. Risk distribution
        high = sum(
            1 for f in scored_flights
            if f["risk_level"] == "High"
        )

        medium = sum(
            1 for f in scored_flights
            if f["risk_level"] == "Medium"
        )

        low = sum(
            1 for f in scored_flights
            if f["risk_level"] == "Low"
        )

        # 6. Highest risk airlines
        airline_risks = []

        for airline, metrics in airline_metrics.items():

            score = calculate_risk_score(
                metrics["disruption_rate"],
                metrics["disruption_rate"],
                metrics["disruption_rate"],
                metrics["average_delay"]
            )

            airline_risks.append({
                "airline": airline,
                "risk_score": score,
                "risk_level": classify_risk(score),
                "disruption_rate": metrics["disruption_rate"],
                "average_delay": round(
                    metrics["average_delay"], 2
                ),
                "total_flights": metrics["total_flights"]
            })

        airline_risks.sort(
            key=lambda x: x["risk_score"],
            reverse=True
        )

        # 7. Airport risk analysis
        airport_risks = []

        for airport in set(departure_metrics) | set(arrival_metrics):

            departure_rate = departure_metrics.get(airport, 0)
            arrival_rate = arrival_metrics.get(airport, 0)

            airport_score = round(
                departure_rate * 0.5
                + arrival_rate * 0.5,
                2
            )

            airport_risks.append({
                "airport": airport,
                "risk_score": airport_score,
                "departure_disruption_rate": departure_rate,
                "arrival_disruption_rate": arrival_rate
            })

        airport_risks.sort(
            key=lambda x: x["risk_score"],
            reverse=True
        )

        # 8. Top 10 riskiest flights
        top_flights = sorted(
            scored_flights,
            key=lambda x: x["risk_score"],
            reverse=True
        )[:10]

        # 9. Overall statistics
        total_flights = len(scored_flights)

        average_risk = round(
            sum(f["risk_score"] for f in scored_flights)
            / total_flights,
            2
        ) if total_flights else 0

        return {
            "status": "success",
            "model_type": "Historical weighted risk model",

            "summary": {
                "total_flights": total_flights,
                "high_risk_flights": high,
                "medium_risk_flights": medium,
                "low_risk_flights": low,
                "average_risk_score": average_risk
            },

            "risk_distribution": {
                "High": high,
                "Medium": medium,
                "Low": low
            },

            "top_risk_airlines": airline_risks[:10],
            "top_risk_airports": airport_risks[:10],
            "top_risk_flights": top_flights
        }

    finally:
        con.close()
