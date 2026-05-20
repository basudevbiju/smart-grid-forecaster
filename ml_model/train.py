import os
import pandas as pd
import psycopg2
import xgboost as xgb
from sklearn.metrics import mean_squared_error
from dotenv import load_dotenv

# Point to the existing .env file in the data_pipeline folder
load_dotenv(dotenv_path='../data_pipeline/.env')

# DB Config
DB_NAME = "grid_data"
DB_USER = "postgres"
DB_PASS = os.getenv("DB_PASS")  # Assuming you actually fixed this
DB_HOST = "localhost"


def load_data():
    print("Pulling data from PostgreSQL...")
    conn = psycopg2.connect(dbname=DB_NAME, user=DB_USER, password=DB_PASS, host=DB_HOST)

    # We want the data ordered by time for time-series forecasting
    query = "SELECT timestamp, demand_megawatts FROM hourly_demand ORDER BY timestamp ASC"
    df = pd.read_sql(query, conn)
    conn.close()
    return df


def engineer_features(df):
    print("Engineering features...")

    # Extract basic time features
    df['hour'] = df['timestamp'].dt.hour
    df['dayofweek'] = df['timestamp'].dt.dayofweek
    df['month'] = df['timestamp'].dt.month

    # Time-series lag feature: What was the demand exactly 24 hours ago?
    df['demand_lag_24h'] = df['demand_megawatts'].shift(24)

    # Shift creates NaN (empty) values for the first 24 rows, so we drop them
    df = df.dropna()
    return df


def train_model():
    df = load_data()

    if len(df) < 50:
        print("Not enough data in the database. Run ingest.py a few more times.")
        return

    df = engineer_features(df)

    # Features (X) and Target (y)
    X = df[['hour', 'dayofweek', 'month', 'demand_lag_24h']]
    y = df['demand_megawatts']

    # Time series split: DO NOT randomly shuffle time-based data.
    # We train on the past, test on the future.
    split_idx = int(len(df) * 0.8)
    X_train, X_test = X.iloc[:split_idx], X.iloc[split_idx:]
    y_train, y_test = y.iloc[:split_idx], y.iloc[split_idx:]

    print(f"Training XGBoost model on {len(X_train)} samples...")
    model = xgb.XGBRegressor(
        objective='reg:squarederror',
        n_estimators=100,
        learning_rate=0.1,
        max_depth=5
    )
    model.fit(X_train, y_train)

    # Test the model
    predictions = model.predict(X_test)
    mse = mean_squared_error(y_test, predictions)
    print(f"Model Mean Squared Error: {mse:.2f}")

    # Save the model artifact
    model_path = "model.json"
    model.save_model(model_path)
    print(f"Model successfully saved to {model_path}")


if __name__ == "__main__":
    train_model()