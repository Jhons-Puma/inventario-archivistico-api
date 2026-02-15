from sqlalchemy import create_engine, text
from sqlalchemy.exc import ProgrammingError

# URL to connect to default database to create the new one
DEFAULT_DB_URL = "postgresql://postgres:admin@localhost:5432/postgres"
TARGET_DB_NAME = "inventario_archivo"

def create_database():
    engine = create_engine(DEFAULT_DB_URL, isolation_level="AUTOCOMMIT")
    with engine.connect() as conn:
        try:
            # Check if database exists
            result = conn.execute(text(f"SELECT 1 FROM pg_database WHERE datname = '{TARGET_DB_NAME}'"))
            if not result.scalar():
                print(f"Creating database '{TARGET_DB_NAME}'...")
                conn.execute(text(f"CREATE DATABASE {TARGET_DB_NAME}"))
                print("Database created successfully!")
            else:
                print(f"Database '{TARGET_DB_NAME}' already exists.")
        except ProgrammingError as e:
            print(f"Error checking/creating database: {e}")
        except Exception as e:
            print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    create_database()
