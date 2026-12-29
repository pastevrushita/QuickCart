
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from uuid import uuid4

from app.database.connection import get_db
from app.models.product import Product
from app.models.order import Order
from app.services.sqs_service import send_order_event

router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)


class OrderItem(BaseModel):
    product_id: int
    quantity: int


class OrderRequest(BaseModel):
    customer_id: int
    items: list[OrderItem]


@router.post("/create")
def create_order(
    order: OrderRequest,
    db: Session = Depends(get_db)
):
    if not order.items:
        raise HTTPException(400, "Order cannot be empty")

    try:
        total = 0
        order_items = []

        for item in order.items:
            if item.quantity <= 0:
                raise HTTPException(400, "Invalid quantity")

            product = (
                db.query(Product)
                .filter(Product.id == item.product_id)
                .with_for_update()
                .first()
            )

            if not product:
                raise HTTPException(404, "Product not found")

            if item.quantity > product.stock:
                raise HTTPException(400, "Insufficient stock")

            product.stock -= item.quantity
            total += product.price * item.quantity

            order_items.append({
                "product_id": product.id,
                "name": product.name,
                "quantity": item.quantity,
                "price": product.price
            })

        new_order = Order(
            order_id=str(uuid4()),
            customer_id=order.customer_id,
            items=order_items,
            total_amount=total,
            status="PLACED"
        )

        db.add(new_order)
        db.commit()
        db.refresh(new_order)

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Order processing failed"
        )

    # Send event after successful database commit
    try:
        message_id = send_order_event({
            "event_type": "ORDER_PLACED",
            "order_id": new_order.order_id,
            "customer_id": new_order.customer_id,
            "total_amount": new_order.total_amount,
            "status": new_order.status
        })

        queue_status = "SENT"

    except Exception:
        # Order is already saved in PostgreSQL.
        # Do not report that the order failed.
        message_id = None
        queue_status = "FAILED"

    return {
        "message": "Order placed successfully",
        "order_id": new_order.order_id,
        "total_amount": new_order.total_amount,
        "status": new_order.status,
        "sqs_status": queue_status,
        "sqs_message_id": message_id
    }


@router.get("/")
def get_orders(db: Session = Depends(get_db)):
    return db.query(Order).all()
