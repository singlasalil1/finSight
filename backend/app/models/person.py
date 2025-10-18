from sqlalchemy import Column, Integer, String, Float
from ..database import Base


class Person(Base):
    __tablename__ = "people"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False, index=True)
    total_given = Column(Float, default=0.0)  # Total money sent/paid
    total_received = Column(Float, default=0.0)  # Total money received
    net_balance = Column(Float, default=0.0)  # total_received - total_given
    transaction_count = Column(Integer, default=0)
