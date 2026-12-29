from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(
    prefix="/cart",
    tags=["Shopping Cart"]
)
cart = {}

class CartItem(BaseModel):
    product_id: int
    quantity: int

@router.post("/add")
def add_to_cart(item: CartItem):

    if item.quantity <= 0:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be greater than zero"
        )

    product_id = str(item.product_id)

    if product_id in cart:
        cart[product_id] += item.quantity
    else:
        cart[product_id] = item.quantity

    return {
        "message": "Product added to cart",
        "cart": cart
    }

@router.get("/")
def view_cart():
    return {
        "cart": cart
    }

@router.delete("/{product_id}")
def remove_from_cart(product_id: int):

    if str(product_id) not in cart:
        raise HTTPException(
            status_code=404,
            detail="Product not found in cart"
        )

    del cart[str(product_id)]

    return {
        "message": "Product removed from cart",
        "cart": cart
    }
