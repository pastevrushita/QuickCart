from sqlalchemy import Column, String, DateTime, func
from app.database.connection import Base


class WorkerStatus(Base):
    __tablename__ = "worker_status"

    worker_name = Column(String(100), primary_key=True)
    status = Column(String(30), nullable=False)
    last_heartbeat = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
