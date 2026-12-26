
import os
import csv
from io import StringIO
from pathlib import Path

from flask import (
    Flask,
    render_template,
    jsonify,
    request,
    session,
    Response
)

from dotenv import load_dotenv

# =========================================================
# ANALYTICS IMPORTS
# =========================================================

from analytics.dashboard_data import (
    get_dashboard_data,
    get_flights_page,
    get_flight_filter_options,
    get_flight_details
)

from analytics.advanced_analytics import (
    get_airline_performance,
    get_airport_performance,
    get_delay_trends,
    get_daily_disruption,
    get_route_performance,
    get_top_disrupted_routes
)

from analytics.weather_analytics import (
    get_weather_disruptions,
    get_weather_by_airport,
    get_weather_by_airline,
    get_monthly_weather_trends
)

from analytics.ai_assistant import get_ai_response
from analytics.alert_analytics import get_disruption_alerts
from analytics.flight_risk import calculate_flight_risk
from analytics.risk_analytics import get_risk_analytics
from analytics.risk_alerts import get_risk_alerts
from analytics.historical_intelligence import get_historical_intelligence
from analytics.predictive_intelligence import get_predictive_intelligence
from analytics.route_intelligence import get_route_intelligence
from analytics.comparison_intelligence import (
    get_comparison_intelligence,
    compare_airlines,
    compare_airports
)
# =========================================================
# APPLICATION CONFIGURATION
# =========================================================

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

app = Flask(__name__)

app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY")

if not app.config["SECRET_KEY"]:
    raise RuntimeError(
        "FLASK_SECRET_KEY is missing. Check your .env file."
    )

app.config["PERMANENT_SESSION_LIFETIME"] = 7200
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


# =========================================================
# DASHBOARD PAGES
# =========================================================



@app.route("/flight-explorer")
def flight_explorer_page():
    data = get_dashboard_data()
    return render_template("flight_explorer.html", **data)


@app.route("/ai-assistant")
def ai_assistant_page():
    data = get_dashboard_data()
    return render_template("ai_assistant.html", **data)


@app.route("/")
def home():
    data = get_dashboard_data()
    return render_template("dashboard.html", **data)


@app.route("/analytics")
def analytics_page():
    return render_template("analytics.html")


@app.route("/routes")
def routes_page():
    return render_template("routes.html")


@app.route("/airports")
def airports_page():
    return render_template("airports.html")


@app.route("/alerts")
def alerts_page():
    return render_template("alerts.html")


# =========================================================
# PHASE 16: FLIGHT RISK DASHBOARD
# =========================================================

@app.route("/risk-dashboard")
def risk_dashboard_page():
    return render_template("risk_dashboard.html")


# =========================================================
# PHASE 17: EARLY WARNING CENTER PAGE
# =========================================================

@app.route("/early-warning")
def early_warning_page():
    return render_template("risk_alerts.html")


# =========================================================
# PHASE 15: FLIGHT DETAIL INTELLIGENCE
# =========================================================

@app.route("/flight/<flight_id>")
def flight_detail_page(flight_id):

    flight = get_flight_details(flight_id)

    if flight is None:
        return render_template(
            "404.html",
            message="Flight not found."
        ), 404

    return render_template(
        "flight_detail.html",
        flight=flight
    )


@app.route("/api/flight/<flight_id>")
def flight_detail_api(flight_id):

    try:
        flight = get_flight_details(flight_id)

        if flight is None:
            return jsonify({
                "status": "error",
                "message": "Flight not found."
            }), 404

        return jsonify({
            "status": "success",
            "flight": flight
        })

    except Exception:
        app.logger.exception("Flight detail API error")

        return jsonify({
            "status": "error",
            "message": "Unable to retrieve flight details."
        }), 500


# =========================================================
# PHASE 16: FLIGHT RISK INTELLIGENCE
# =========================================================

@app.route("/api/flight-risk/<flight_id>")
def flight_risk_api(flight_id):

    try:
        result = calculate_flight_risk(flight_id)

        if result is None:
            return jsonify({
                "status": "error",
                "message": "Flight not found."
            }), 404

        return jsonify({
            "status": "success",
            "risk": result
        }), 200

    except Exception:
        app.logger.exception("Flight risk API error")

        return jsonify({
            "status": "error",
            "message": "Unable to calculate flight risk."
        }), 500


# =========================================================
# PHASE 16: RISK ANALYTICS API
# =========================================================

@app.route("/api/risk-analytics")
def risk_analytics_api():

    try:
        result = get_risk_analytics()
        return jsonify(result), 200

    except Exception:
        app.logger.exception("Risk analytics API error")

        return jsonify({
            "status": "error",
            "message": "Unable to generate risk analytics."
        }), 500


# =========================================================
# PHASE 17: ADVANCED RISK ALERTS API
# =========================================================

@app.route("/api/risk-alerts")
def risk_alerts_api():

    try:
        result = get_risk_alerts()

        if result.get("status") != "success":
            return jsonify(result), 500

        return jsonify(result), 200

    except Exception:
        app.logger.exception("Advanced risk alerts API error")

        return jsonify({
            "status": "error",
            "message": "Unable to generate risk alerts.",
            "alerts": []
        }), 500


# =========================================================
# HEALTH CHECK
# =========================================================

@app.route("/health")
def health():

    return jsonify({
        "application": "FLYBIT",
        "status": "healthy",
        "phase": 17,
        "database": "DuckDB",

        "features": {
            "flight_explorer": True,
            "flight_detail_intelligence": True,
            "flight_risk_prediction": True,
            "risk_analytics": True,
            "advanced_risk_alerts": True,
            "early_warning_center": True,
            "advanced_analytics": True,
            "route_intelligence": True,
            "airport_intelligence": True,
            "gemini_ai": True,
            "ai_conversation_memory": True,
            "csv_export": True,
            "disruption_alerts": True,
            "weather_analytics": True
        }
    })


# =========================================================
# FLIGHT EXPLORER API
# =========================================================

@app.route("/api/flights")
def flights_api():

    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 100, type=int)

    search = request.args.get("search", "")
    status = request.args.get("status", "all")
    airline = request.args.get("airline", "all")
    airport = request.args.get("airport", "all")

    departure_airport = request.args.get(
        "departure_airport", "all"
    )

    arrival_airport = request.args.get(
        "arrival_airport", "all"
    )

    date_from = request.args.get("date_from", "")
    date_to = request.args.get("date_to", "")

    sort_by = request.args.get(
        "sort_by", "scheduled_departure"
    )

    sort_order = request.args.get("sort_order", "desc")

    result = get_flights_page(
        page=page,
        per_page=per_page,
        search=search,
        status=status,
        airline=airline,
        airport=airport,
        departure_airport=departure_airport,
        arrival_airport=arrival_airport,
        date_from=date_from,
        date_to=date_to,
        sort_by=sort_by,
        sort_order=sort_order
    )

    return jsonify(result)


@app.route("/api/flights/filters")
def flight_filter_options_api():
    return jsonify(get_flight_filter_options())


# =========================================================
# FLIGHT CSV EXPORT
# =========================================================

@app.route("/api/flights/export")
def export_flights_csv():

    search = request.args.get("search", "")
    status = request.args.get("status", "all")
    airline = request.args.get("airline", "all")
    airport = request.args.get("airport", "all")

    departure_airport = request.args.get(
        "departure_airport", "all"
    )

    arrival_airport = request.args.get(
        "arrival_airport", "all"
    )

    date_from = request.args.get("date_from", "")
    date_to = request.args.get("date_to", "")

    sort_by = request.args.get(
        "sort_by", "scheduled_departure"
    )

    sort_order = request.args.get("sort_order", "desc")

    first_result = get_flights_page(
        page=1,
        per_page=500,
        search=search,
        status=status,
        airline=airline,
        airport=airport,
        departure_airport=departure_airport,
        arrival_airport=arrival_airport,
        date_from=date_from,
        date_to=date_to,
        sort_by=sort_by,
        sort_order=sort_order
    )

    all_flights = list(first_result.get("flights", []))

    total_pages = first_result.get("total_pages", 1)

    for page_number in range(2, total_pages + 1):

        page_result = get_flights_page(
            page=page_number,
            per_page=500,
            search=search,
            status=status,
            airline=airline,
            airport=airport,
            departure_airport=departure_airport,
            arrival_airport=arrival_airport,
            date_from=date_from,
            date_to=date_to,
            sort_by=sort_by,
            sort_order=sort_order
        )

        all_flights.extend(
            page_result.get("flights", [])
        )

    if not all_flights:
        return jsonify({
            "status": "error",
            "message": "No flights found for the selected filters."
        }), 404

    output = StringIO()

    fieldnames = list(all_flights[0].keys())

    writer = csv.DictWriter(
        output,
        fieldnames=fieldnames,
        extrasaction="ignore"
    )

    writer.writeheader()
    writer.writerows(all_flights)

    csv_data = "\ufeff" + output.getvalue()

    output.close()

    return Response(
        csv_data,
        mimetype="text/csv",
        headers={
            "Content-Disposition":
                "attachment; filename=FLYBIT_Flight_Export.csv"
        }
    )


# =========================================================
# ADVANCED ANALYTICS APIs
# =========================================================

@app.route("/api/advanced/airlines")
def advanced_airlines_api():
    return jsonify(get_airline_performance())


@app.route("/api/advanced/airports")
def advanced_airports_api():
    return jsonify(get_airport_performance())


@app.route("/api/advanced/routes")
def advanced_routes_api():
    return jsonify(get_route_performance())


@app.route("/api/advanced/disrupted-routes")
def disrupted_routes_api():

    limit = request.args.get("limit", 10, type=int)
    limit = max(1, min(limit, 100))

    return jsonify(
        get_top_disrupted_routes(limit=limit)
    )


@app.route("/api/advanced/daily-disruptions")
def daily_disruptions_api():
    return jsonify(get_daily_disruption())


@app.route("/api/advanced/monthly-trends")
def monthly_trends_api():
    return jsonify(get_delay_trends())


# =========================================================
# WEATHER ANALYTICS APIs
# =========================================================

@app.route("/api/weather/summary")
def weather_summary_api():
    return jsonify(get_weather_disruptions())


@app.route("/api/weather/airports")
def weather_airports_api():
    return jsonify(get_weather_by_airport())


@app.route("/api/weather/airlines")
def weather_airlines_api():
    return jsonify(get_weather_by_airline())


@app.route("/api/weather/monthly-trends")
def weather_monthly_trends_api():
    return jsonify(get_monthly_weather_trends())


# =========================================================
# DISRUPTION ALERT CENTER API
# =========================================================

@app.route("/api/alerts")
def disruption_alerts_api():

    try:
        result = get_disruption_alerts()
        return jsonify(result)

    except Exception:
        app.logger.exception("Disruption alert API error")

        return jsonify({
            "status": "error",
            "message": "Unable to generate disruption alerts."
        }), 500


# =========================================================
# GEMINI AI ASSISTANT
# =========================================================

@app.route("/api/ai-assistant", methods=["POST"])
def ai_assistant_api():

    try:
        data = request.get_json(silent=True) or {}

        question = data.get("question", "")

        if not isinstance(question, str):
            return jsonify({
                "error": "Question must be text."
            }), 400

        question = question.strip()

        if not question:
            return jsonify({
                "error": "Please enter a question."
            }), 400

        if len(question) > 4000:
            return jsonify({
                "error": "Question is too long."
            }), 400

        session.permanent = True

        conversation_history = session.get(
            "ai_conversation", []
        )

        result = get_ai_response(
            question,
            conversation_history=conversation_history
        )

        if not isinstance(result, dict):
            result = {
                "answer": str(result),
                "type": "gemini",
                "source": "Gemini AI + FLYBIT database"
            }

        answer = result.get("answer", "")

        if not answer:
            return jsonify({
                "error": "AI assistant returned an empty response."
            }), 502

        if result.get("type") == "error":
            return jsonify(result), 502

        conversation_history.append({
            "role": "user",
            "content": question
        })

        conversation_history.append({
            "role": "assistant",
            "content": answer
        })

        session["ai_conversation"] = conversation_history[-12:]

        return jsonify({
            "question": question,
            "answer": answer,
            "type": result.get("type", "gemini"),
            "source": result.get(
                "source",
                "Gemini AI + FLYBIT database"
            ),
            "conversation_active": True
        })

    except Exception:
        app.logger.exception("AI assistant error")

        return jsonify({
            "error": "AI assistant encountered an internal error."
        }), 500


@app.route("/api/ai-assistant/clear", methods=["POST"])
def clear_ai_conversation():

    session.pop("ai_conversation", None)

    return jsonify({
        "status": "success",
        "message": "Conversation cleared."
    })

@app.route("/api/historical-intelligence")
def historical_intelligence_api():
    try:
        result = get_historical_intelligence()

        if result.get("status") != "success":
            return jsonify(result), 500

        return jsonify(result), 200

    except Exception:
        app.logger.exception("Historical intelligence API error")

        return jsonify({
            "status": "error",
            "message": "Unable to load historical intelligence."
        }), 500

@app.route("/historical-intelligence")
def historical_intelligence_page():
    return render_template("historical_intelligence.html")

@app.route("/api/predictive-intelligence")
def predictive_intelligence_api():
    try:
        result = get_predictive_intelligence()

        if result.get("status") != "success":
            return jsonify(result), 500

        return jsonify(result), 200

    except Exception:
        app.logger.exception("Predictive intelligence API error")

        return jsonify({
            "status": "error",
            "message": "Unable to generate predictive intelligence."
        }), 500


@app.route("/predictive-intelligence")
def predictive_intelligence_page():
    return render_template("predictive_intelligence.html")  

@app.route("/api/route-intelligence")
def route_intelligence_api():
    try:
        result = get_route_intelligence()

        if result.get("status") != "success":
            return jsonify(result), 500

        return jsonify(result), 200

    except Exception:
        app.logger.exception("Route intelligence API error")

        return jsonify({
            "status": "error",
            "message": "Unable to generate route intelligence."
        }), 500  

@app.route("/route-intelligence")
def route_intelligence_page():
    return render_template("route_intelligence.html")    

@app.route("/api/comparison-intelligence")
def comparison_intelligence_api():
    try:
        result = get_comparison_intelligence()

        if result.get("status") != "success":
            return jsonify(result), 500

        return jsonify(result), 200

    except Exception:
        app.logger.exception("Comparison intelligence API error")
        return jsonify({
            "status": "error",
            "message": "Unable to generate comparison intelligence."
        }), 500


@app.route("/api/compare-airlines/<first_name>/<second_name>")
def compare_airlines_api(first_name, second_name):
    try:
        result = compare_airlines(first_name, second_name)

        if result.get("status") != "success":
            return jsonify(result), 404

        return jsonify(result), 200

    except Exception:
        app.logger.exception("Airline comparison API error")
        return jsonify({"status": "error"}), 500


@app.route("/api/compare-airports/<first_code>/<second_code>")
def compare_airports_api(first_code, second_code):
    try:
        result = compare_airports(first_code, second_code)

        if result.get("status") != "success":
            return jsonify(result), 404

        return jsonify(result), 200

    except Exception:
        app.logger.exception("Airport comparison API error")
        return jsonify({"status": "error"}), 500


@app.route("/comparison-intelligence")
def comparison_intelligence_page():
    return render_template("comparison_intelligence.html")    
# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5003,
        debug=False,
        use_reloader=False
    )
