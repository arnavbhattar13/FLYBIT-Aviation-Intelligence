
import os
import json
import duckdb

from pathlib import Path
from dotenv import load_dotenv
from google import genai


# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]
DB_FILE = BASE_DIR / "data" / "warehouse" / "flybit.duckdb"

load_dotenv(BASE_DIR / ".env")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)


# ==========================================
# GEMINI CLIENT
# ==========================================

def get_gemini_client():

    if not GEMINI_API_KEY:
        raise ValueError(
            "Gemini API key not found in .env file."
        )

    return genai.Client(api_key=GEMINI_API_KEY)


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_connection():
    return duckdb.connect(
        str(DB_FILE),
        read_only=True
    )


# ==========================================
# FLIGHT DATABASE CONTEXT
# ==========================================

def get_flight_context():

    con = get_connection()

    try:

        summary = con.execute("""
            SELECT
                COUNT(*),

                COUNT(*) FILTER (
                    WHERE status = 'Delayed'
                ),

                COUNT(*) FILTER (
                    WHERE status = 'Cancelled'
                ),

                COUNT(*) FILTER (
                    WHERE status = 'On Time'
                ),

                ROUND(
                    100.0 * COUNT(*) FILTER (
                        WHERE status = 'On Time'
                    ) / NULLIF(COUNT(*), 0), 2
                ),

                ROUND(
                    AVG(delay_minutes) FILTER (
                        WHERE status = 'Delayed'
                    ), 2
                )

            FROM flights
        """).fetchone()

        airlines = con.execute("""
            SELECT
                airline,
                COUNT(*),
                COUNT(*) FILTER (
                    WHERE status = 'Delayed'
                ),
                COUNT(*) FILTER (
                    WHERE status = 'Cancelled'
                ),
                ROUND(
                    100.0 * COUNT(*) FILTER (
                        WHERE status = 'Delayed'
                    ) / NULLIF(COUNT(*), 0), 2
                )

            FROM flights
            GROUP BY airline
            ORDER BY 5 DESC
        """).fetchall()

        airports = con.execute("""
            SELECT
                departure_airport,
                COUNT(*),
                COUNT(*) FILTER (
                    WHERE status = 'Delayed'
                ),
                COUNT(*) FILTER (
                    WHERE status = 'Cancelled'
                ),
                ROUND(
                    100.0 * COUNT(*) FILTER (
                        WHERE status IN ('Delayed', 'Cancelled')
                    ) / NULLIF(COUNT(*), 0), 2
                )

            FROM flights
            GROUP BY departure_airport
            ORDER BY 5 DESC
        """).fetchall()

        reasons = con.execute("""
            SELECT
                disruption_reason,
                COUNT(*)

            FROM flights
            WHERE status = 'Delayed'
            GROUP BY disruption_reason
            ORDER BY 2 DESC
        """).fetchall()

        monthly = con.execute("""
            SELECT
                STRFTIME(
                    DATE_TRUNC('month', scheduled_departure),
                    '%B %Y'
                ),
                COUNT(*),
                COUNT(*) FILTER (
                    WHERE status IN ('Delayed', 'Cancelled')
                ),
                ROUND(
                    100.0 * COUNT(*) FILTER (
                        WHERE status IN ('Delayed', 'Cancelled')
                    ) / NULLIF(COUNT(*), 0), 2
                )

            FROM flights
            GROUP BY DATE_TRUNC('month', scheduled_departure)
            ORDER BY DATE_TRUNC('month', scheduled_departure)
        """).fetchall()

        routes = con.execute("""
            SELECT
                departure_airport || ' -> ' || arrival_airport,
                COUNT(*),
                COUNT(*) FILTER (
                    WHERE status IN ('Delayed', 'Cancelled')
                ),
                ROUND(
                    100.0 * COUNT(*) FILTER (
                        WHERE status IN ('Delayed', 'Cancelled')
                    ) / NULLIF(COUNT(*), 0), 2
                )

            FROM flights
            GROUP BY departure_airport, arrival_airport
            ORDER BY 4 DESC
            LIMIT 20
        """).fetchall()

        return {
            "data_source": "FLYBIT simulated flight database",

            "summary": {
                "total_flights": summary[0],
                "delayed_flights": summary[1],
                "cancelled_flights": summary[2],
                "on_time_flights": summary[3],
                "on_time_rate": summary[4],
                "average_delay_minutes": summary[5]
            },

            "airline_performance": [
                {
                    "airline": r[0],
                    "total_flights": r[1],
                    "delayed_flights": r[2],
                    "cancelled_flights": r[3],
                    "delay_rate": r[4]
                }
                for r in airlines
            ],

            "airport_performance": [
                {
                    "airport": r[0],
                    "departures": r[1],
                    "delayed_flights": r[2],
                    "cancelled_flights": r[3],
                    "disruption_rate": r[4]
                }
                for r in airports
            ],

            "disruption_reasons": [
                {
                    "reason": r[0],
                    "total": r[1]
                }
                for r in reasons
            ],

            "monthly_trends": [
                {
                    "month": r[0],
                    "total_flights": r[1],
                    "disruptions": r[2],
                    "disruption_rate": r[3]
                }
                for r in monthly
            ],

            "top_disrupted_routes": [
                {
                    "route": r[0],
                    "total_flights": r[1],
                    "disruptions": r[2],
                    "disruption_rate": r[3]
                }
                for r in routes
            ]
        }

    finally:
        con.close()


# ==========================================
# BUILD CONVERSATION HISTORY
# ==========================================

def build_conversation_context(conversation_history):

    if not conversation_history:
        return "This is the beginning of the conversation."

    messages = []

    for message in conversation_history[-12:]:

        role = message.get("role", "user")
        content = message.get("content", "")

        if role not in ("user", "assistant"):
            continue

        if not isinstance(content, str):
            continue

        messages.append(
            f"{role.upper()}: {content}"
        )

    return "\n".join(messages)


# ==========================================
# MAIN AI RESPONSE
# ==========================================

def get_ai_response(question, conversation_history=None):

    question = question.strip()

    if not question:
        return {
            "answer": "Please enter a question.",
            "type": "error"
        }

    if conversation_history is None:
        conversation_history = []

    try:

        client = get_gemini_client()

        flight_context = get_flight_context()

        previous_conversation = (
            build_conversation_context(
                conversation_history
            )
        )

        system_instruction = """
You are FLYBIT AI, an intelligent conversational
assistant integrated into a flight intelligence platform.

GENERAL CAPABILITIES:

- Answer general knowledge questions.
- Explain complex topics in simple language.
- Understand natural human language.
- Understand informal English and common spelling mistakes.
- Answer aviation and airline questions.
- Help users understand flight operations.
- Analyse flight statistics.
- Compare airlines, airports and routes.
- Explain business insights and trends.
- Maintain conversational context.
- Answer follow-up questions.

DATABASE RULES:

- FLYBIT uses simulated flight records.
- Never describe this dataset as live flight data.
- Use the supplied database context for FLYBIT statistics.
- Never invent database figures.
- Never claim that simulated results represent real-world rankings.
- If requested data is missing, explain that clearly.

CONVERSATION RULES:

- Read previous messages before answering.
- Understand references such as "it", "that airline",
  "what about the other one", and "explain more".
- Use previous messages to understand follow-up questions.
- If a new question changes the subject, answer the new subject.
- Do not unnecessarily repeat previous answers.

ANSWER STYLE:

- Friendly and professional.
- Natural conversational English.
- Direct answer first.
- Use examples where helpful.
- Use Markdown formatting where appropriate.
- Explain technical concepts simply.
- Do not restrict answers to aviation.
"""

        prompt = f"""
{system_instruction}

FLYBIT DATABASE INFORMATION:

{json.dumps(flight_context, indent=2)}

PREVIOUS CONVERSATION:

{previous_conversation}

CURRENT USER QUESTION:

{question}

Answer the current question using the conversation
history when relevant.
"""

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )

        answer = response.text

        if not answer:
            return {
                "answer": "I couldn't generate a response. Please try again.",
                "type": "error"
            }

        return {
            "answer": answer.strip(),
            "type": "gemini",
            "source": "Gemini AI + FLYBIT database"
        }

    except Exception as error:

        print("FLYBIT AI ERROR:", str(error))

        return {
            "answer": (
                "I'm having trouble connecting to my AI service. "
                "Please try again."
            ),
            "type": "error"
        }
