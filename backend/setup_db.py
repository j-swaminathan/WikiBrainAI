import os
from sqlalchemy import create_engine
from passlib.context import CryptContext
from dotenv import load_dotenv
import models  
from db import Base, engine

load_dotenv()

# Setup hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def init_db():
    print("Creating tables in MySQL...")
    Base.metadata.create_all(bind=engine)
    
    # Add an initial user
    from sqlalchemy.orm import Session
    db = Session(bind=engine)
    
    username = os.getenv("USERNAME") or "admin"
    password = os.getenv("PASSWORD") or "adminpass"
    
    # Check if user already exists
    existing_user = db.query(models.User).filter(models.User.username == username).first()
    if not existing_user:
        hashed_pw = pwd_context.hash(password)
        new_user = models.User(username=username, hashed_password=hashed_pw)
        db.add(new_user)
        db.commit()
        print(f"User '{username}' created successfully!")
    else:
        print("User already exists.")
    db.close()

if __name__ == "__main__":
    init_db()