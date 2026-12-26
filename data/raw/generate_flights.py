
import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
from pathlib import Path

# Reproducible simulated data
random.seed(42)
np.random.seed(42)

BASE_DIR = Path(__file__).resolve().parents[2]
OUTPUT_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

airports = [
    ("DEL", "Indira Gandhi International", "India"),
    ("BOM", "Chhatrapati Shivaji Maharaj International", "India"),
    ("BLR", "Kempegowda International", "India"),
    ("HYD", "Rajiv Gandhi International", "India"),
    ("MAA", "Chennai International", "India"),
    ("CCU", "Netaji Subhas Chandra Bose International", "India"),
    ("DXB", "Dubai International", "UAE"),
    ("SIN", "Singapore Changi", "Singapore"),
    ("LHR", "Heathrow", "United Kingdom"),
    ("JFK", "John F Kennedy International", "USA"),
    ("CDG", "Charles de Gaulle", "France"),
    ("HND", "Haneda", "Japan"),
    ("SYD", "Sydney Airport", "Australia"),
    ("FRA", "Frankfurt Airport", "Germany"),
    ("DOH", "Hamad International", "Qatar")
]

airlines = [
    "IndiGo", "Air India", "SpiceJet", "Akasa Air",
    "Emirates", "Qatar Airways", "Singapore Airlines",
    "British Airways", "Lufthansa", "Air France",
    "American Airlines", "Japan Airlines"
]

reasons = [
    "Weather",
    "Technical Issue",
    "Air Traffic",
    "Late Aircraft",
    "Crew Availability",
    "Operational Issue"
]

flight_count = 20000
records = []

start_date = datetime(2026, 1, 1)

for i in range(flight_count):

    departure_airport, arrival_airport = random.sample(airports, 2)

    airline = random.choice(airlines)
    flight_number = f"{random.randint(100, 9999)}"

    scheduled_departure = start_date + timedelta(
        minutes=random.randint(0, 364 * 24 * 60)
    )

    delay = max(0, int(np.random.normal(18, 35)))

    status = (
        "Cancelled" if random.random() < 0.025
        else "Delayed" if delay >= 15
        else "On Time"
    )

    if status == "Cancelled":
        delay = 0

    actual_departure = (
        scheduled_departure + timedelta(minutes=delay)
        if status != "Cancelled"
        else None
    )

    records.append({
        "flight_id": i + 1,
        "flight_number": f"{airline[:2].upper()}{flight_number}",
        "airline": airline,
        "departure_airport": departure_airport[0],
        "departure_city": departure_airport[1],
        "departure_country": departure_airport[2],
        "arrival_airport": arrival_airport[0],
        "arrival_city": arrival_airport[1],
        "arrival_country": arrival_airport[2],
        "scheduled_departure": scheduled_departure,
        "actual_departure": actual_departure,
        "delay_minutes": delay,
        "status": status,
        "disruption_reason": (
            random.choice(reasons)
            if status in ["Delayed", "Cancelled"]
            else "None"
        )
    })

df = pd.DataFrame(records)

csv_path = OUTPUT_DIR / "flights.csv"
df.to_csv(csv_path, index=False)

print("FLYBIT flight data generated successfully!")
print("Total records:", len(df))
print("Airlines:", df["airline"].nunique())
print("Airports:", pd.concat([
    df["departure_airport"], df["arrival_airport"]
]).nunique())
print("\nFlight status summary:")
print(df["status"].value_counts())
print("\nSaved to:", csv_path)
