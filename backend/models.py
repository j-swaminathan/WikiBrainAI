from sqlalchemy import Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base

from db import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True)
    hashed_password = Column(String(255))