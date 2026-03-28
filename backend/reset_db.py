import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import models

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL"))

def reset_db():
    print("Resetting Database...")
    try:
        with engine.connect() as conn:
            # Enable PostGIS explicitly
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis CASCADE;"))
            
            # Drop all tables in correct order or cascaded
            print("Dropping all tables...")
            conn.execute(text("DROP TABLE IF EXISTS achievements CASCADE;"))
            conn.execute(text("DROP TABLE IF EXISTS gps_logs CASCADE;"))
            conn.execute(text("DROP TABLE IF EXISTS territories CASCADE;"))
            conn.execute(text("DROP TABLE IF EXISTS users CASCADE;"))
            conn.commit()
            
            print("Creating all tables...")
            models.Base.metadata.create_all(bind=engine)
            conn.commit()
            print("Database reset and initialized successfully.")
            
            # Verify tables
            from sqlalchemy import inspect
            inspector = inspect(engine)
            print(f"Verified Tables: {inspector.get_table_names()}")
            
    except Exception as e:
        print(f"Error during reset: {e}")

if __name__ == "__main__":
    reset_db()
