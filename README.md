# ⚡ Smart Grid Forecaster - Hourly Energy Demand Predictor

Smart Grid Forecaster is a full-stack, containerized machine learning application built to predict regional electricity demand.

It helps grid operators and data scientists input temporal parameters, anchor them with historical load data, and receive highly accurate megawatt (MW) predictions instantly.

The project combines:

- React (Vite) frontend dashboard
- FastAPI backend
- XGBoost regression modeling
- Autoregressive feature engineering (24h lag)
- Full Docker & Docker Compose containerization

Instead of simply guessing seasonal averages, the system anchors its predictions using historical lag. The model relies on the PJM Interconnection dataset to understand the complex relationship between time-of-day human behavior and actual power grid stress.

## UseCase

Imagine managing a regional power grid. 

Demand fluctuates wildly based on time, day, and weather. If you underestimate demand, you get rolling blackouts. If you overestimate, you waste millions of dollars over-generating power. 

Grid operators do not have time to manually calculate these fluctuations. 

They may ask:
- Is demand going to spike at 6 PM today?
- How much does a Wednesday differ from a Sunday?
- How do we account for an unexpected heatwave?
- What should our baseline generation target be?

Smart Grid Forecaster was built to answer those questions instantly.

The goal is to turn chaotic grid consumption data into a clear, actionable megawatt prediction.

Before:
> "It's June and it's hot. Just spin up the backup generators and hope we don't trip the grid."

After:
> "Yesterday's demand was 42,000 MW. Based on the 24-hour lag and current temporal features, the model predicts exactly 44,265 MW for this hour. Adjust generation accordingly."

## Problem

Power grid consumption is highly volatile and difficult to forecast using standard linear metrics.

A single prediction must account for:
- Hour of the day (peak vs. off-peak)
- Day of the week (industrial weekdays vs. residential weekends)
- Month (seasonal heating and cooling variations)
- Immediate historical context (lagging indicators)

Standard forecasting often ignores the immediate past, making it blind to sudden anomalies like extreme weather or local events. 

This creates a major operational gap, especially for:
- Grid operators balancing load
- Energy traders pricing futures
- Utility companies managing infrastructure
- Researchers studying consumption behaviors

Smart Grid Forecaster addresses this gap by requiring a 24-hour lag feature, forcing the model to acknowledge current, real-world conditions rather than just historical averages.

## Solution

Smart Grid Forecaster lets users input current time parameters and immediate past demand to receive an accurate load forecast.

The system provides:
- A clean, interactive UI for inputting grid parameters
- Fast, containerized API endpoints for programmatic access
- Instant inference using a trained XGBoost Regressor
- Built-in data validation for model inputs
- A scalable architecture ready for cloud deployment

The result is a dashboard that abstracts away the complex machine learning pipeline and simply gives the user the number they need to make infrastructure decisions.

## Core Idea

Smart Grid Forecaster is built around one principle:

> Machine learning for time-series data must be grounded in immediate historical context, not just calendar dates.

The system does not blindly ask the model what the demand is in June. 

Instead:
1. The user inputs the target Hour, Day, and Month.
2. The user inputs the critical `Demand 24h Ago` lag feature.
3. The React frontend sends a validated payload to the FastAPI backend.
4. The backend loads the pre-trained XGBoost model and executes inference.
5. The exact predicted megawatt (MW) value is returned to the dashboard.

This makes the final output dynamic, accurate, and highly responsive to sudden real-world changes.

## Live Analysis Flow

```text
User inputs time variables and historical lag on the React UI
        ↓
Frontend sends POST request over Docker's internal network
        ↓
FastAPI backend receives and validates the JSON payload
        ↓
System formats the data into an XGBoost DMatrix
        ↓
Model.json is loaded into memory
        ↓
XGBoost calculates the predicted electricity demand
        ↓
Backend returns the calculated MW value
        ↓
Frontend displays the final prediction to the user
