from sqlalchemy import Column, String, DateTime, func
from app.database.connection import Base


class ProcessedEvent(Base):
    __tablename__ = "processed_events"

    event_key = Column(String(200), primary_key=True)
    event_type = Column(String(50), nullable=False)
    order_id = Column(String(100), nullable=False)
    processed_at = Column(DateTime, server_default=func.now(), nullable=False)