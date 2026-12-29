
from sqlalchemy import Column, Integer, String, Float, JSON
from app.database.connection import Base
class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(String(100), unique=True, nullable=False)
    customer_id = Column(Integer, nullable=False)
    items = Column(JSON, nullable=False)
    total_amount = Column(Float, nullable=False)
    status = Column(String(50), default="PLACED")
