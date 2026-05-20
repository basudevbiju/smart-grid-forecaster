import os
import requests
import psycopg2
from psycopg2.extras import execute_values
from dotenv import load_dotenv
from datetime import datetime

# Load the environment variables (including that key you just leaked)
load_dotenv()

API_KEY = os.getenv("EIA_API_KEY")
# We are pulling hourly demand for the Texas Grid (ERCOT) as an example
EIA_URL = f"https://api.eia.gov/v2/electricity/rto/region-data/data/?api_key={API_KEY}&frequency=hourly&data[0]=value&facets[respondent][]=ERCO&sort[0][column]=period&sort[0][direction]=desc&offset=0&length=2000"

DB_NAME = "grid_data"
DB_USER = "postgres"
DB_PASS = os.getenv("DB_PASS")  # Make sure you changed this in your local file
DB_HOST = "localhost"


def fetch_data():
    print("Fetching data from EIA API...")
    response = requests.get(EIA_URL)
    if response.status_code != 200:
        print(f"Failed to fetch data: {response.text}")
        return []

    data = response.json().get('response', {}).get('data', [])
    records = []

    for row in data:
        try:
            # The EIA API returns periods like "2024-05-19T14"
            period_str = row.get('period')
            # Parse the string into a real datetime object
            timestamp = datetime.strptime(period_str, "%Y-%m-%dT%H")
            demand = float(row.get('value', 0))
            region = row.get('respondent')

            records.append((timestamp, demand, region))
        except Exception as e:
            print(f"Skipping row due to error: {e}")

    return records


def insert_data(records):
    if not records:
        print("No records to insert.")
        return

    print(f"Inserting {len(records)} records into the database...")
    conn = psycopg2.connect(dbname=DB_NAME, user=DB_USER, password=DB_PASS, host=DB_HOST)
    cursor = conn.cursor()

    # Use ON CONFLICT to avoid crashing if we fetch the same hour twice
    insert_query = """
                   INSERT INTO hourly_demand (timestamp, demand_megawatts, region)
                   VALUES %s ON CONFLICT (timestamp) DO NOTHING; \
                   """

    execute_values(cursor, insert_query, records)
    conn.commit()

    cursor.close()
    conn.close()
    print("Database updated successfully.")


if __name__ == "__main__":
    new_data = fetch_data()
    insert_data(new_data)