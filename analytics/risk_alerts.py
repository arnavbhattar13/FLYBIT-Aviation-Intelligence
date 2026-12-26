
from datetime import datetime, timezone

from analytics.risk_analytics import get_risk_analytics


# =========================================================
# FLYBIT ADVANCED RISK ALERT ENGINE
# =========================================================

# These are experimental thresholds for simulated data.
# They are not real-world aviation safety thresholds.

AIRLINE_WARNING_THRESHOLD = 55.0
AIRLINE_CRITICAL_THRESHOLD = 56.5

AIRPORT_WARNING_THRESHOLD = 55.0
AIRPORT_CRITICAL_THRESHOLD = 57.0

FLIGHT_CRITICAL_THRESHOLD = 60.0


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def safe_float(value, default=0.0):

    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def create_alert(
    alert_id,
    severity,
    category,
    title,
    message,
    entity,
    metric,
    metric_value,
    threshold,
    recommendation
):

    return {
        "alert_id": alert_id,
        "severity": severity,
        "category": category,
        "title": title,
        "message": message,
        "entity": entity,
        "metric": metric,
        "metric_value": round(metric_value, 2),
        "threshold": threshold,
        "recommendation": recommendation,
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat()
    }


# =========================================================
# AIRLINE RISK ALERTS
# =========================================================

def generate_airline_alerts(airlines):

    alerts = []

    for airline in airlines:

        name = airline.get("airline", "Unknown Airline")

        disruption_rate = safe_float(
            airline.get("disruption_rate")
        )

        risk_score = safe_float(
            airline.get("risk_score")
        )

        if disruption_rate >= AIRLINE_CRITICAL_THRESHOLD:

            severity = "Critical"

        elif disruption_rate >= AIRLINE_WARNING_THRESHOLD:

            severity = "Warning"

        else:

            continue

        alerts.append(
            create_alert(
                alert_id=f"AIRLINE-{name.replace(' ', '-').upper()}",
                severity=severity,
                category="Airline Risk",
                title=f"{name} has elevated disruption risk",
                message=(
                    f"{name} has a historical disruption rate "
                    f"of {disruption_rate:.2f}%."
                ),
                entity=name,
                metric="Disruption Rate",
                metric_value=disruption_rate,
                threshold=(
                    AIRLINE_CRITICAL_THRESHOLD
                    if severity == "Critical"
                    else AIRLINE_WARNING_THRESHOLD
                ),
                recommendation=(
                    "Review historical delay patterns, "
                    "operational performance and disruption trends."
                )
            )
        )

    return alerts


# =========================================================
# AIRPORT RISK ALERTS
# =========================================================

def generate_airport_alerts(airports):

    alerts = []

    for airport in airports:

        code = airport.get("airport", "Unknown")

        risk_score = safe_float(
            airport.get("risk_score")
        )

        if risk_score >= AIRPORT_CRITICAL_THRESHOLD:

            severity = "Critical"

        elif risk_score >= AIRPORT_WARNING_THRESHOLD:

            severity = "Warning"

        else:

            continue

        alerts.append(
            create_alert(
                alert_id=f"AIRPORT-{code.upper()}",
                severity=severity,
                category="Airport Risk",
                title=f"{code} has elevated disruption risk",
                message=(
                    f"Airport {code} has a historical risk score "
                    f"of {risk_score:.2f}/100."
                ),
                entity=code,
                metric="Airport Risk Score",
                metric_value=risk_score,
                threshold=(
                    AIRPORT_CRITICAL_THRESHOLD
                    if severity == "Critical"
                    else AIRPORT_WARNING_THRESHOLD
                ),
                recommendation=(
                    "Review departure and arrival disruption "
                    "patterns at this airport."
                )
            )
        )

    return alerts


# =========================================================
# FLIGHT RISK ALERTS
# =========================================================

def generate_flight_alerts(flights):

    alerts = []

    for flight in flights:

        flight_id = flight.get("flight_id")

        flight_number = flight.get(
            "flight_number",
            "Unknown Flight"
        )

        airline = flight.get(
            "airline",
            "Unknown Airline"
        )

        departure = flight.get(
            "departure_airport",
            "Unknown"
        )

        arrival = flight.get(
            "arrival_airport",
            "Unknown"
        )

        risk_score = safe_float(
            flight.get("risk_score")
        )

        if risk_score < FLIGHT_CRITICAL_THRESHOLD:
            continue

        alerts.append(
            create_alert(
                alert_id=f"FLIGHT-{flight_id}",
                severity="Critical",
                category="Flight Risk",
                title=f"Critical risk detected for {flight_number}",
                message=(
                    f"{airline} flight {flight_number}, "
                    f"{departure} to {arrival}, has a historical "
                    f"risk score of {risk_score:.2f}/100."
                ),
                entity=str(flight_id),
                metric="Flight Risk Score",
                metric_value=risk_score,
                threshold=FLIGHT_CRITICAL_THRESHOLD,
                recommendation=(
                    "Review the flight's historical risk factors "
                    "and verify operational information."
                )
            )
        )

    return alerts


# =========================================================
# MAIN RISK ALERT ENGINE
# =========================================================

def get_risk_alerts():

    try:

        analytics = get_risk_analytics()

        if analytics.get("status") != "success":

            return {
                "status": "error",
                "message": "Risk analytics unavailable.",
                "alerts": []
            }

        airlines = analytics.get(
            "top_risk_airlines", []
        )

        airports = analytics.get(
            "top_risk_airports", []
        )

        flights = analytics.get(
            "top_risk_flights", []
        )

        alerts = []

        alerts.extend(
            generate_airline_alerts(airlines)
        )

        alerts.extend(
            generate_airport_alerts(airports)
        )

        alerts.extend(
            generate_flight_alerts(flights)
        )

        severity_order = {
            "Critical": 0,
            "Warning": 1,
            "Info": 2
        }

        alerts.sort(
            key=lambda alert: (
                severity_order.get(
                    alert["severity"], 3
                ),
                -alert["metric_value"]
            )
        )

        critical_count = sum(
            1 for alert in alerts
            if alert["severity"] == "Critical"
        )

        warning_count = sum(
            1 for alert in alerts
            if alert["severity"] == "Warning"
        )

        return {
            "status": "success",
            "engine": "FLYBIT Advanced Risk Alert Engine",
            "model_type": analytics.get(
                "model_type",
                "Historical weighted risk model"
            ),
            "generated_at": datetime.now(
                timezone.utc
            ).isoformat(),

            "summary": {
                "total_alerts": len(alerts),
                "critical_alerts": critical_count,
                "warning_alerts": warning_count
            },

            "thresholds": {
                "airline_warning": AIRLINE_WARNING_THRESHOLD,
                "airline_critical": AIRLINE_CRITICAL_THRESHOLD,
                "airport_warning": AIRPORT_WARNING_THRESHOLD,
                "airport_critical": AIRPORT_CRITICAL_THRESHOLD,
                "flight_critical": FLIGHT_CRITICAL_THRESHOLD
            },

            "alerts": alerts,

            "disclaimer": (
                "Alerts are generated from historical simulated "
                "flight data and experimental weighted risk scores. "
                "They are not live operational warnings or "
                "confirmed aviation safety assessments."
            )
        }

    except Exception:

        return {
            "status": "error",
            "message": "Unable to generate advanced risk alerts.",
            "alerts": []
        }
