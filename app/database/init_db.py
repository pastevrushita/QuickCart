from app.database.connection import engine, Base
from app.models.product import Product
from app.models.order import Order
from app.models.processed_event import ProcessedEvent
from app.models.worker_status import WorkerStatus

Base.metadata.create_all(bind=engine)

print("QuickCart database tables created successfully!")