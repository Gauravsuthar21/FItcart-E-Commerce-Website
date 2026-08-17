import os
from fastapi import FastAPI, Request, status
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.database import Base, engine
from app import models  # noqa: F401 ensure models are registered
from app.routers import (
    auth, users, categories, products, cart, wishlist, addresses,
    orders, reviews, contact, admin_users, analytics, inventory, pages,
)

os.makedirs("uploads/products", exist_ok=True)

app = FastAPI(title="FitCart API", description="Premium Gym E-Commerce Platform", version="1.0.0")

Base.metadata.create_all(bind=engine)

app.mount("/static", StaticFiles(directory="frontend/static"), name="static")
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

templates = Jinja2Templates(directory="frontend/templates")

# API routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(categories.router)
app.include_router(products.router)
app.include_router(cart.router)
app.include_router(wishlist.router)
app.include_router(addresses.router)
app.include_router(orders.router)
app.include_router(reviews.router)
app.include_router(contact.router)
app.include_router(admin_users.router)
app.include_router(analytics.router)
app.include_router(inventory.router)

# Page routers (server-rendered)
app.include_router(pages.router)


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    if request.url.path.startswith("/api"):
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})
    if exc.status_code == 404:
        return templates.TemplateResponse(request, "errors/404.html", {}, status_code=404)
    if exc.status_code == 403:
        return templates.TemplateResponse(request, "errors/403.html", {}, status_code=403)
    return templates.TemplateResponse(
        request, "errors/500.html", {"detail": exc.detail}, status_code=exc.status_code
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(status_code=422, content={"detail": exc.errors()})


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    if request.url.path.startswith("/api"):
        return JSONResponse(status_code=500, content={"detail": "Internal server error"})
    return templates.TemplateResponse(request, "errors/500.html", {"detail": str(exc)}, status_code=500)
