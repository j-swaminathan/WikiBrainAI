from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
import models

MYSQL_URL="mysql+pymysql://admin:adminpass@localhost:3306/sentinelle_db"
engine = create_engine(os.getenv("MYSQL_URL", MYSQL_URL), echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Dependency to get a DB session in our routes
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()