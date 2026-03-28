import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()
url = os.getenv("DATABASE_URL")

try:
    engine = create_engine(url)
    with engine.connect() as conn:
        print("Connecting to database...")
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis;"))
        conn.commit()
        result = conn.execute(text("SELECT PostGIS_Version();")).fetchone()
        print(f"PostGIS version: {result[0]}")
        print("Connection successful!")
except Exception as e:
    print(f"Error: {e}")
