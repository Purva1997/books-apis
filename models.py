from sqlalchemy import Column, Integer, String, Boolean
from database import Base, engine

def create_tables():
    Base.metadata.create_all(engine)


class Admin(Base):
    __tablename__ = "admin"
    id = Column(Integer, primary_key=True)
    username = Column(String(40), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    disabled = Column(Boolean, default=False)



class Book(Base):
    __tablename__ = "book"
    id = Column(Integer, primary_key=True)
    name = Column(String(40), nullable = False)
    author = Column(String(40), nullable = False)
    price = Column(Integer, nullable = False)