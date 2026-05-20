from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from contextlib import asynccontextmanager
import xgboost as xgb
import pandas as pd
import os

MODEL_PATH = "../ml_model/model.json"
model = xgb.XGBRegressor()


# Modern lifespan event handler to load the model on startup
@asynccontextmanager
async def lifespan(app: FastAPI):
    if not os.path.exists(MODEL_PATH):
        raise RuntimeError(f"Model file missing at {MODEL_PATH}. Go back and run train.py.")
    model.load_model(MODEL_PATH)
    print("XGBoost Model loaded successfully.")
    yield
    # We could put shutdown logic here, but we don't need any


# Initialize API
app = FastAPI(
    title="Smart Grid Forecaster API",
    description="Predicts energy load using XGBoost",
    lifespan=lifespan
)
from fastapi.middleware.cors import CORSMiddleware

# Initialize API
app = FastAPI(
    title="Smart Grid Forecaster API",
    description="Predicts energy load using XGBoost",
    lifespan=lifespan
)

# Add CORS to allow your React app to talk to this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins for local development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Define the exact JSON structure the API expects
class PredictRequest(BaseModel):
    hour: int
    dayofweek: int
    month: int
    demand_lag_24h: float


@app.post("/predict")
def predict_demand(req: PredictRequest):
    try:
        # Format the incoming data so XGBoost can read it
        input_data = pd.DataFrame([{
            "hour": req.hour,
            "dayofweek": req.dayofweek,
            "month": req.month,
            "demand_lag_24h": req.demand_lag_24h
        }])

        # Run inference
        prediction = model.predict(input_data)

        return {
            "predicted_demand_mw": float(prediction[0]),
            "inputs_used": req.model_dump()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))