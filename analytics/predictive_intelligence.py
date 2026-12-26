
from analytics.advanced_analytics import get_delay_trends


def safe_float(value):
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


def get_month_label(value):
    """Convert a month value into a readable label."""
    if hasattr(value, "strftime"):
        return value.strftime("%Y-%m")

    text = str(value or "")
    return text[:7] if len(text) >= 7 else text


def linear_forecast(values):
    """
    Calculate a simple least-squares linear forecast.
    Returns the next estimated value and trend slope.
    """
    count = len(values)

    if count < 2:
        return (values[-1] if values else 0.0), 0.0

    x_values = list(range(count))
    x_mean = sum(x_values) / count
    y_mean = sum(values) / count

    denominator = sum(
        (x - x_mean) ** 2 for x in x_values
    )

    if denominator == 0:
        return y_mean, 0.0

    slope = sum(
        (x - x_mean) * (y - y_mean)
        for x, y in zip(x_values, values)
    ) / denominator

    intercept = y_mean - slope * x_mean
    forecast = intercept + slope * count

    return forecast, slope


def get_predictive_intelligence():
    try:
        monthly_data = get_delay_trends()

        if not isinstance(monthly_data, list) or not monthly_data:
            return {
                "status": "error",
                "message": "Monthly historical data is unavailable."
            }

        # Sort months chronologically.
        monthly_data = sorted(
            monthly_data,
            key=lambda item: str(item.get("month", ""))
        )

        history = []

        for item in monthly_data:
            rate = safe_float(item.get("disruption_rate"))

            history.append({
                "month": get_month_label(item.get("month")),
                "disruption_rate": round(rate, 2),
                "average_delay": round(
                    safe_float(item.get("average_delay")), 2
                )
            })

        rates = [
            item["disruption_rate"]
            for item in history
        ]

        latest_rate = rates[-1]
        recent_values = rates[-6:]
        moving_average_values = rates[-3:]

        three_month_average = (
            sum(moving_average_values) /
            len(moving_average_values)
        )

        forecast, slope = linear_forecast(recent_values)

        # Keep forecast within a meaningful percentage range.
        forecast = max(0.0, min(100.0, forecast))

        change = forecast - latest_rate

        if change > 0.25:
            trend_direction = "Increasing"
        elif change < -0.25:
            trend_direction = "Decreasing"
        else:
            trend_direction = "Stable"

        # Experimental heuristic, not a statistical probability.
        volatility = (
            sum(abs(value - three_month_average)
                for value in moving_average_values)
            / len(moving_average_values)
        )

        confidence_score = max(
            30,
            min(
                85,
                80 - (volatility * 3) - (abs(slope) * 2)
            )
        )

        if confidence_score >= 70:
            confidence_level = "High"
        elif confidence_score >= 50:
            confidence_level = "Moderate"
        else:
            confidence_level = "Low"

        return {
            "status": "success",
            "engine": "FLYBIT Experimental Predictive Intelligence Engine",
            "data_type": "Historical simulated flight data",
            "model_type": "Six-month linear trend extrapolation",
            "summary": {
                "months_analyzed": len(history),
                "latest_month": history[-1]["month"],
                "latest_disruption_rate": round(latest_rate, 2),
                "three_month_moving_average": round(
                    three_month_average, 2
                ),
                "forecast_next_month": round(forecast, 2),
                "forecast_change": round(change, 2),
                "trend_direction": trend_direction,
                "trend_slope": round(slope, 4)
            },
            "confidence": {
                "score": round(confidence_score, 2),
                "level": confidence_level,
                "meaning": (
                    "Experimental heuristic based on recent trend "
                    "volatility. It is not a calibrated probability."
                )
            },
            "historical_data": history,
            "forecast_data": {
                "latest_observed_rate": round(latest_rate, 2),
                "moving_average": round(
                    three_month_average, 2
                ),
                "next_month_estimate": round(forecast, 2)
            },
            "disclaimer": (
                "This experimental forecast uses historical simulated "
                "flight records. It is not a live aviation forecast, "
                "a safety assessment, or a guarantee of future conditions."
            )
        }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error)
        }
