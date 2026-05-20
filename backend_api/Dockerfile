FROM python:3.11-slim

WORKDIR /app

# Copy the backend requirements and install them
COPY backend_api/requirements.txt .
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies required by XGBoost
RUN apt-get update && apt-get install -y libgomp1

# Copy the backend requirements and install them
COPY backend_api/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the backend code and the trained model
COPY backend_api/ ./backend_api/
COPY ml_model/ ./ml_model/

# Set the working directory to where main.py lives
WORKDIR /app/backend_api

EXPOSE 8000

# Run the Uvicorn server
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]