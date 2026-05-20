import os

import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

DB_NAME = "grid_data"
DB_USER = "postgres"
DB_PASS = os.getenv("DB_PASS") # Do not forget to change this again
DB_HOST = "localhost"


def create_database():
    print("Connecting to default postgres database...")
    # Connect to the default 'postgres' db to create the new one
    conn = psycopg2.connect(dbname="postgres", user=DB_USER, password=DB_PASS, host=DB_HOST)
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cursor = conn.cursor()

    # Check if database exists
    cursor.execute(f"SELECT 1 FROM pg_catalog.pg_database WHERE datname = '{DB_NAME}'")
    exists = cursor.fetchone()

    if not exists:
        print(f"Creating database {DB_NAME}...")
        cursor.execute(f"CREATE DATABASE {DB_NAME}")
    else:
        print(f"Database {DB_NAME} already exists.")

    cursor.close()
    conn.close()


def setup_tables():
    print(f"Connecting to {DB_NAME} to create tables...")
    conn = psycopg2.connect(dbname=DB_NAME, user=DB_USER, password=DB_PASS, host=DB_HOST)
    cursor = conn.cursor()

    cursor.execute("""
                   CREATE TABLE IF NOT EXISTS hourly_demand
                   (
                       timestamp
                       TIMESTAMP
                       PRIMARY
                       KEY,
                       demand_megawatts
                       NUMERIC,
                       region
                       VARCHAR
                   (
                       50
                   )
                       );
                   """)

    conn.commit()
    cursor.close()
    conn.close()
    print("Table setup complete.")


if __name__ == "__main__":
    create_database()
    setup_tables()