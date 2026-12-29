
from app.database.connection import SessionLocal
from app.models.product import Product

products = [
    {"name": "HP Pavilion Laptop", "price": 55999, "stock": 12},
    {"name": "Samsung Galaxy Smartphone", "price": 24999, "stock": 20},
    {"name": "Sony Wireless Headphones", "price": 2999, "stock": 25},
    {"name": "Apple Smartwatch", "price": 8999, "stock": 10},
    {"name": "Logitech Wireless Mouse", "price": 799, "stock": 35},
    {"name": "Mechanical Gaming Keyboard", "price": 2499, "stock": 18},
    {"name": "Dell Full HD Monitor", "price": 12999, "stock": 14},
    {"name": "SanDisk 128GB USB Drive", "price": 999, "stock": 40},
    {"name": "JBL Bluetooth Speaker", "price": 3499, "stock": 16},
    {"name": "Ambrane Power Bank", "price": 1499, "stock": 30},
    {"name": "Logitech HD Webcam", "price": 2299, "stock": 15},
    {"name": "Samsung Android Tablet", "price": 18999, "stock": 9},
    {"name": "TP-Link WiFi Router", "price": 1799, "stock": 22},
    {"name": "OnePlus Earbuds", "price": 1999, "stock": 24},
    {"name": "Portable SSD 1TB", "price": 6999, "stock": 11},
]

db = SessionLocal()

try:
    existing_names = {
        name for (name,) in db.query(Product.name).all()
    }

    new_products = [
        Product(**item)
        for item in products
        if item["name"] not in existing_names
    ]

    db.add_all(new_products)
    db.commit()

    print(f"Successfully added {len(new_products)} products.")
    print(f"Skipped {len(products) - len(new_products)} existing products.")

except Exception as e:
    db.rollback()
    print("Error:", e)

finally:
    db.close()
