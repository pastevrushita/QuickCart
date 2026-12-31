from pathlib import Path
import time

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, Response
from fastapi.staticfiles import StaticFiles

from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

from app.api import products, cart, orders, dashboard

app = FastAPI(
    title="QuickCart API",
    description="Real-Time E-Commerce & Order Processing Platform",
    version="1.0.0"
)

REQUEST_COUNT = Counter(
    "quickcart_http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status_code"]
)

REQUEST_LATENCY = Histogram(
    "quickcart_http_request_duration_seconds",
    "HTTP request duration",
    ["method", "endpoint"]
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


@app.middleware("http")
async def prometheus_monitoring(request: Request, call_next):

    # Exclude Prometheus scraping from application metrics
    if request.url.path == "/metrics":
        return await call_next(request)

    start_time = time.perf_counter()

    response = await call_next(request)

    duration = time.perf_counter() - start_time

    route = request.scope.get("route")
    endpoint = getattr(route, "path", request.url.path)

    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=endpoint,
        status_code=str(response.status_code)
    ).inc()

    REQUEST_LATENCY.labels(
        method=request.method,
        endpoint=endpoint
    ).observe(duration)

    return response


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


@app.get("/metrics")
def metrics():
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard_page():
    dashboard_file = BASE_DIR / "templates" / "dashboard.html"
    return HTMLResponse(
        content=dashboard_file.read_text(encoding="utf-8")
    )
