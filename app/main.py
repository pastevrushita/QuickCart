
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from app.api import products, cart, orders, dashboard

app = FastAPI(
    title="QuickCart API",
    description="Real-Time E-Commerce & Order Processing Platform",
    version="1.0.0"
)

BASE_DIR = Path(__file__).resolve().parent

app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static"
)

app.include_router(products.router)
app.include_router(cart.router)
app.include_router(orders.router)
app.include_router(dashboard.router)


@app.get("/")
def home():
    return {
        "message": "Welcome to QuickCart!",
        "status": "Online"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard_page():
    dashboard_file = BASE_DIR / "templates" / "dashboard.html"
    return HTMLResponse(
        content=dashboard_file.read_text(encoding="utf-8")
    )
