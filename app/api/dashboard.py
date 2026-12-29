
from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.order import Order
from app.models.product import Product
from app.models.worker_status import WorkerStatus

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)


@router.get("/metrics")
def dashboard_metrics(db: Session = Depends(get_db)):
    total_orders = db.query(Order).count()

    completed_orders = db.query(Order).filter(
        Order.status == "COMPLETED"
    ).count()

    processing_orders = db.query(Order).filter(
        Order.status == "PROCESSING"
    ).count()

    placed_orders = db.query(Order).filter(
        Order.status == "PLACED"
    ).count()

    products = db.query(Product).order_by(Product.id).all()

    total_stock = sum(product.stock for product in products)

    low_stock = [
        {
            "id": product.id,
            "name": product.name,
            "stock": product.stock
        }
        for product in products
        if product.stock <= 5
    ]

    recent_orders = (
        db.query(Order)
        .order_by(Order.id.desc())
        .limit(10)
        .all()
    )

    worker = db.get(WorkerStatus, "quickcart-worker")

    worker_status = "OFFLINE"

    if worker and worker.last_heartbeat:
        heartbeat = worker.last_heartbeat

        if heartbeat.tzinfo is None:
            heartbeat = heartbeat.replace(tzinfo=timezone.utc)

        age = (
            datetime.now(timezone.utc) - heartbeat
        ).total_seconds()

        if age <= 35:
            worker_status = worker.status

    return {
        "orders": {
            "total": total_orders,
            "completed": completed_orders,
            "processing": processing_orders,
            "placed": placed_orders
        },
        "inventory": {
            "total_products": len(products),
            "total_stock": total_stock,
            "low_stock": low_stock,
            "products": [
                {
                    "id": p.id,
                    "name": p.name,
                    "price": p.price,
                    "stock": p.stock
                }
                for p in products
            ]
        },
        "recent_orders": [
            {
                "id": o.id,
                "order_id": o.order_id,
                "customer_id": o.customer_id,
                "total_amount": o.total_amount,
                "status": o.status
            }
            for o in recent_orders
        ],
        "worker": {
            "name": "quickcart-worker",
            "status": worker_status
        },
        "api": {
            "status": "healthy"
        }
    }
