from sqlalchemy import text
from app.core.database import engine

try:
    with engine.connect() as connection:
        result = connection.execute(text("SELECT DATABASE()"))
        database_name = result.scalar()

        print("Database connection successful!")
        print("Connected database:", database_name)

except Exception as e:
    print("Database connection failed!")
    print("Error:", e)