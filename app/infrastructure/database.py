from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Configure Database URL
# Usually this should be in an environment variable. Using default for localhost.
SQLALCHEMY_DATABASE_URL = "postgresql://postgres:admin@localhost:5432/inventario_archivo"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
