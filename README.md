# ✈️ FLYBIT – Flight Disruption Intelligence Platform

**An AI-powered aviation intelligence platform for flight disruption monitoring, risk analytics, predictive insights, and airport performance analysis.**

<p align="center">

[![Live Demo](https://img.shields.io/badge/Live-Demo-success?style=for-the-badge)](https://flybit-2fvh.onrender.com)
[![Python](https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-Framework-black?style=for-the-badge&logo=flask)](https://flask.palletsprojects.com/)
[![DuckDB](https://img.shields.io/badge/Database-DuckDB-yellow?style=for-the-badge)](https://duckdb.org/)

</p>

## 🌐 Live Application

**Try FLYBIT:** https://flybit-2fvh.onrender.com

**Health Check:** https://flybit-2fvh.onrender.com/health

*Note: The application uses simulated aviation data for demonstration and analytics purposes. It is not connected to live airline operational systems.*

---

## 📌 Project Overview

FLYBIT is an aviation intelligence and flight disruption monitoring platform designed to analyze flight performance, identify disruption patterns, monitor airport operations, and provide data-driven insights.

The platform combines aviation analytics, risk monitoring, predictive intelligence, and an AI-powered assistant in a centralized dashboard.

It transforms simulated flight records into meaningful operational insights through interactive dashboards, analytical tools, and AI-assisted querying.

## 📸 Application Screenshots

### Main Dashboard
![FLYBIT Dashboard](screenshots/dashboard.png)

### Flight Explorer
![Flight Explorer](screenshots/flight-explorer.png)

### Advanced Analytics
![Analytics](screenshots/analytics.png)

### AI Assistant
![AI Assistant](screenshots/ai-assistant.png)

## 🚀 Key Features

### 1. Aviation Dashboard
- Centralized aviation intelligence dashboard.
- Flight performance KPIs.
- Disruption monitoring and operational summaries.
- Interactive visualizations.

### 2. Flight Explorer
- Browse flight records.
- Search and filter flight information.
- Monitor delayed, cancelled, and on-time flights.
- Export flight records as CSV.

### 3. Advanced Analytics
- Airline performance analysis.
- Airport disruption analysis.
- Daily disruption trends.
- Weather-related disruption analytics.

### 4. Risk Intelligence
- Flight risk monitoring.
- Advanced risk analytics.
- Early warning center.
- Disruption alerts and risk indicators.

### 5. Predictive Intelligence
- Flight risk prediction capabilities.
- Historical disruption intelligence.
- Predictive insights for aviation operations.

### 6. Route & Airport Intelligence
- Route intelligence.
- Airport performance monitoring.
- Route comparison and operational analysis.

### 7. Gemini AI Assistant
- AI-powered aviation queries.
- Natural-language interaction with analytical information.
- Context-aware AI conversation capabilities.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, Flask |
| Database | DuckDB |
| Data Processing | Pandas, NumPy |
| Frontend | HTML, CSS, JavaScript |
| Visualization | Chart.js |
| AI Integration | Google Gemini API |
| Deployment | Render |
| Version Control | Git, GitHub |

## 🏗️ System Architecture

```text
                 USER
                   |
                   v
          FLYBIT WEB DASHBOARD
                   |
                   v
             FLASK BACKEND
                   |
        +----------+----------+
        |          |          |
        v          v          v
    DuckDB     Analytics   Gemini AI
    Database   Engine      Assistant
        |          |
        v          v
   Flight Data  Risk & Predictive
                Intelligence
        |
        v
   Interactive Dashboard
        |
        v
   Aviation Insights
```

## 📊 Demonstration Dataset

FLYBIT uses a simulated aviation dataset containing:

- 20,000 flight records.
- 12 airlines.
- 15 airports.
- Flight departure and arrival information.
- Scheduled and actual departure information.
- Delay duration and disruption status.
- Disruption reason information.

**Important:** All flight records and operational statistics are simulated. They should not be interpreted as actual airline performance data.

## 💻 Run Locally

### Prerequisites
- Python installed.
- Git installed.
- Google Gemini API key (for AI assistant functionality).

### Installation

```powershell
git clone https://github.com/arnavbhattar13/FLYBIT-Aviation-Intelligence.git

cd FLYBIT-Aviation-Intelligence

python -m venv venv

.\venv\Scripts\Activate.ps1

python -m pip install --upgrade pip

pip install -r requirements.txt
```

### Environment Variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
FLASK_SECRET_KEY=your_secret_key
```

Never commit your `.env` file or expose API keys publicly.

### Run the Application

```powershell
python app.py
```

Open:

http://127.0.0.1:5000

## ☁️ Deployment

FLYBIT is deployed using Render.

Live application:

https://flybit-2fvh.onrender.com

The application uses a production Gunicorn server.

## 🔍 Health Monitoring

The application provides a health endpoint:

```text
GET /health
```

It reports application status, database information, and available feature indicators.

## 🔮 Future Enhancements

- Integration with real-time aviation data APIs.
- More advanced machine learning prediction models.
- Improved flight disruption forecasting.
- Real-time airport operational monitoring.
- Advanced route optimization.
- Expanded AI-powered aviation insights.

## 👨‍💻 Developer

**Arnav Bhattar**

B.Tech – Computer Science & Engineering

GitHub: https://github.com/arnavbhattar13

Project: FLYBIT – Flight Disruption Intelligence Platform

---

<p align="center">
  <b>FLYBIT – Turning Aviation Data into Intelligence.</b>
</p>
