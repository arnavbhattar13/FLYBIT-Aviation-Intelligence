
from analytics.advanced_analytics import (
    get_airline_performance,
    get_airport_performance
)


def safe_float(value):
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


def safe_int(value):
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return 0


def rank_airlines(airlines):
    ranked = []

    for airline in airlines:
        total = safe_int(airline.get("total_flights"))
        on_time = safe_int(airline.get("on_time_flights"))
        delayed = safe_int(airline.get("delayed_flights"))
        cancelled = safe_int(airline.get("cancelled_flights"))

        on_time_rate = safe_float(airline.get("on_time_rate"))
        delay_rate = safe_float(airline.get("delay_rate"))
        average_delay = safe_float(
            airline.get("average_delay_minutes")
        )

        # Experimental performance score.
        # Higher on-time performance is better.
        # Delays and cancellations reduce the score.
        performance_score = max(
            0,
            min(
                100,
                on_time_rate
                - (delay_rate * 0.15)
                - ((cancelled / total * 100) * 0.25 if total else 0)
            )
        )

        ranked.append({
            **airline,
            "total_flights": total,
            "on_time_flights": on_time,
            "delayed_flights": delayed,
            "cancelled_flights": cancelled,
            "performance_score": round(performance_score, 2)
        })

    return sorted(
        ranked,
        key=lambda x: x["performance_score"],
        reverse=True
    )


def rank_airports(airports):
    ranked = []

    for airport in airports:
        total = safe_int(airport.get("total_departures"))
        on_time = safe_int(airport.get("on_time_flights"))
        delayed = safe_int(airport.get("delayed_flights"))
        cancelled = safe_int(airport.get("cancelled_flights"))

        disruption_rate = safe_float(
            airport.get("disruption_rate")
        )

        average_delay = safe_float(
            airport.get("average_delay_minutes")
        )

        reliability_score = max(
            0,
            min(100, 100 - disruption_rate)
        )

        ranked.append({
            **airport,
            "total_departures": total,
            "on_time_flights": on_time,
            "delayed_flights": delayed,
            "cancelled_flights": cancelled,
            "reliability_score": round(reliability_score, 2)
        })

    return sorted(
        ranked,
        key=lambda x: x["reliability_score"],
        reverse=True
    )


def compare_airlines(first_name, second_name):
    airlines = rank_airlines(get_airline_performance())

    first = next(
        (a for a in airlines
         if a["airline"].lower() == first_name.lower()),
        None
    )

    second = next(
        (a for a in airlines
         if a["airline"].lower() == second_name.lower()),
        None
    )

    if not first or not second:
        return {
            "status": "error",
            "message": "One or both airlines were not found."
        }

    winner = (
        first["airline"]
        if first["performance_score"] > second["performance_score"]
        else second["airline"]
        if second["performance_score"] > first["performance_score"]
        else "Tie"
    )

    return {
        "status": "success",
        "comparison_type": "Airline comparison",
        "first_airline": first,
        "second_airline": second,
        "winner": winner,
        "score_difference": round(
            abs(
                first["performance_score"]
                - second["performance_score"]
            ),
            2
        )
    }


def compare_airports(first_code, second_code):
    airports = rank_airports(get_airport_performance())

    first = next(
        (a for a in airports
         if a["airport"].lower() == first_code.lower()),
        None
    )

    second = next(
        (a for a in airports
         if a["airport"].lower() == second_code.lower()),
        None
    )

    if not first or not second:
        return {
            "status": "error",
            "message": "One or both airports were not found."
        }

    winner = (
        first["airport"]
        if first["reliability_score"] > second["reliability_score"]
        else second["airport"]
        if second["reliability_score"] > first["reliability_score"]
        else "Tie"
    )

    return {
        "status": "success",
        "comparison_type": "Airport comparison",
        "first_airport": first,
        "second_airport": second,
        "winner": winner,
        "score_difference": round(
            abs(
                first["reliability_score"]
                - second["reliability_score"]
            ),
            2
        )
    }


def get_comparison_intelligence():
    try:
        airlines = rank_airlines(get_airline_performance())
        airports = rank_airports(get_airport_performance())

        if not airlines or not airports:
            return {
                "status": "error",
                "message": "Insufficient airline or airport data."
            }

        return {
            "status": "success",
            "engine": "FLYBIT Comparative Intelligence Engine",
            "data_type": "Historical simulated flight data",

            "summary": {
                "total_airlines": len(airlines),
                "total_airports": len(airports),
                "best_airline": airlines[0]["airline"],
                "best_airline_score": airlines[0]["performance_score"],
                "lowest_ranked_airline": airlines[-1]["airline"],
                "most_reliable_airport": airports[0]["airport"],
                "most_reliable_airport_score": airports[0]["reliability_score"],
                "least_reliable_airport": airports[-1]["airport"]
            },

            "airline_rankings": airlines,
            "airport_rankings": airports,

            "disclaimer": (
                "Comparisons use historical simulated flight records. "
                "Performance and reliability scores are experimental "
                "indicators, not live operational or safety assessments."
            )
        }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error)
        }
