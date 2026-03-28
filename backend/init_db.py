import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import models

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)

def init_db():
    print("Initializing Database...")
    try:
        with engine.connect() as conn:
            # Enable PostGIS
            print("Enabling PostGIS extension...")
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis;"))
            conn.commit()
            print("PostGIS enabled.")
        
        # Create all tables
        print("Creating tables...")
        models.Base.metadata.create_all(bind=engine)
        print("Tables created successfully.")
        
    except Exception as e:
        print(f"Error initializing database: {e}")

if __name__ == "__main__":
    init_db()
