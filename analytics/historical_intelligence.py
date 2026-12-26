
from analytics.advanced_analytics import (
    get_daily_disruption,
    get_delay_trends,
    get_airline_performance,
    get_airport_performance
)


def safe_float(value):
    try:
        return round(float(value or 0), 2)
    except (TypeError, ValueError):
        return 0.0


def get_historical_intelligence():
    try:
        daily_data = get_daily_disruption()
        monthly_data = get_delay_trends()
        airline_data = get_airline_performance()
        airport_data = get_airport_performance()

        if not isinstance(daily_data, list):
            daily_data = []

        if not isinstance(monthly_data, list):
            monthly_data = []

        if not isinstance(airline_data, list):
            airline_data = []

        if not isinstance(airport_data, list):
            airport_data = []

        # Highest and lowest disruption weekdays
        highest_day = max(
            daily_data,
            key=lambda x: safe_float(x.get("disruption_rate")),
            default={}
        )

        lowest_day = min(
            daily_data,
            key=lambda x: safe_float(x.get("disruption_rate")),
            default={}
        )

        # Highest and lowest disruption months
        highest_month = max(
            monthly_data,
            key=lambda x: safe_float(x.get("disruption_rate")),
            default={}
        )

        lowest_month = min(
            monthly_data,
            key=lambda x: safe_float(x.get("disruption_rate")),
            default={}
        )

        # Monthly average disruption rate
        monthly_rates = [
            safe_float(item.get("disruption_rate"))
            for item in monthly_data
        ]

        average_monthly_disruption = (
            round(sum(monthly_rates) / len(monthly_rates), 2)
            if monthly_rates else 0
        )

        # Airline ranking by disruption rate
        airline_ranking = sorted(
            airline_data,
            key=lambda x: safe_float(
                x.get("disruption_rate", x.get("delay_rate", 0))
            ),
            reverse=True
        )

        # Airport ranking by disruption rate
        airport_ranking = sorted(
            airport_data,
            key=lambda x: safe_float(
                x.get("disruption_rate", x.get("delay_rate", 0))
            ),
            reverse=True
        )

        return {
            "status": "success",
            "engine": "FLYBIT Historical Intelligence Engine",
            "data_type": "Historical simulated flight data",

            "summary": {
                "months_analyzed": len(monthly_data),
                "weekdays_analyzed": len(daily_data),
                "average_monthly_disruption_rate":
                    average_monthly_disruption
            },

            "insights": {
                "highest_disruption_day": {
                    "day": highest_day.get("day_name"),
                    "disruption_rate": safe_float(
                        highest_day.get("disruption_rate")
                    )
                },

                "lowest_disruption_day": {
                    "day": lowest_day.get("day_name"),
                    "disruption_rate": safe_float(
                        lowest_day.get("disruption_rate")
                    )
                },

                "highest_disruption_month": {
                    "month": highest_month.get("month"),
                    "disruption_rate": safe_float(
                        highest_month.get("disruption_rate")
                    )
                },

                "lowest_disruption_month": {
                    "month": lowest_month.get("month"),
                    "disruption_rate": safe_float(
                        lowest_month.get("disruption_rate")
                    )
                }
            },

            "daily_trends": daily_data,
            "monthly_trends": monthly_data,

            "airline_ranking": airline_ranking[:10],
            "airport_ranking": airport_ranking[:10],

            "disclaimer": (
                "Insights are generated from historical simulated "
                "flight records. They do not represent live aviation "
                "conditions or guaranteed future predictions."
            )
        }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error)
        }
