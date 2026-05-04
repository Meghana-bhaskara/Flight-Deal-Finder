from sqlalchemy import create_engine, Column, Integer, String, Date, Float
from sqlalchemy.orm import declarative_base, sessionmaker

engine = create_engine("sqlite:///flightfinder.db")
Base = declarative_base()
SessionLocal = sessionmaker(bind=engine)

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)  # will store hash

class Preference(Base):
    __tablename__ = "preferences"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    from_city = Column(String, nullable=False)
    to_city = Column(String, nullable=False)
    departure_date = Column(String, nullable=False)
    max_budget = Column(Float, nullable=False)

def init_db():
    Base.metadata.create_all(bind=engine)
