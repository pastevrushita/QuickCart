from app.database.connection import SessionLocal
from app.models.product import Product

db = SessionLocal()

products = [
    Product(name="Laptop", price=55000, stock=10),
    Product(name="Smartphone", price=25000, stock=15),
    Product(name="Headphones", price=2000, stock=30)
]

try:
    for product in products:
        existing = db.query(Product).filter(
            Product.name == product.name
        ).first()

        if not existing:
            db.add(product)

    db.commit()
    print("Products inserted successfully!")

except Exception as e:
    db.rollback()
    print("Error:", e)

finally:
    db.close()
