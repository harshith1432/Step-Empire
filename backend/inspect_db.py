import os
from sqlalchemy import create_engine, inspect
from dotenv import load_dotenv

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL"))
inspector = inspect(engine)

tables = inspector.get_table_names()
print(f"ALL TABLES: {tables}")

for table in tables:
    print(f"\nTABLE: {table}")
    for column in inspector.get_columns(table):
        print(f" - {column['name']} ({column['type']})")

if 'users' not in tables:
    print("\nCRITICAL: 'users' table is MISSING!")
else:
    print("\nSUCCESS: 'users' table exists.")
