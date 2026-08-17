from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.product import Category
from app.dependencies.auth import get_current_user_optional

router = APIRouter(tags=["Pages"])
templates = Jinja2Templates(directory="frontend/templates")


def base_ctx(request: Request, db: Session):
    user = get_current_user_optional(request, None, db)
    categories = db.query(Category).order_by(Category.name).all()
    return {"request": request, "user": user, "categories": categories}


@router.get("/")
def home(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "shop/home.html", base_ctx(request, db))


@router.get("/products")
def products_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "shop/products.html", base_ctx(request, db))


@router.get("/products/{product_id}")
def product_detail_page(product_id: int, request: Request, db: Session = Depends(get_db)):
    ctx = base_ctx(request, db)
    ctx["product_id"] = product_id
    return templates.TemplateResponse(request, "shop/product_detail.html", ctx)


@router.get("/cart")
def cart_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "cart/cart.html", base_ctx(request, db))


@router.get("/wishlist")
def wishlist_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "cart/wishlist.html", base_ctx(request, db))


@router.get("/checkout")
def checkout_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "orders/checkout.html", base_ctx(request, db))


@router.get("/orders")
def orders_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "orders/my_orders.html", base_ctx(request, db))


@router.get("/orders/{order_id}")
def order_detail_page(order_id: int, request: Request, db: Session = Depends(get_db)):
    ctx = base_ctx(request, db)
    ctx["order_id"] = order_id
    return templates.TemplateResponse(request, "orders/order_detail.html", ctx)


@router.get("/login")
def login_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "auth/login.html", base_ctx(request, db))


@router.get("/register")
def register_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "auth/register.html", base_ctx(request, db))


@router.get("/forgot-password")
def forgot_password_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "auth/forgot_password.html", base_ctx(request, db))


@router.get("/admin/login")
def admin_login_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "auth/admin_login.html", base_ctx(request, db))


@router.get("/profile")
def profile_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "profile/profile.html", base_ctx(request, db))


@router.get("/addresses")
def addresses_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "profile/addresses.html", base_ctx(request, db))


@router.get("/contact")
def contact_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "shop/contact.html", base_ctx(request, db))


@router.get("/faq")
def faq_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "shop/faq.html", base_ctx(request, db))


# ---------------- Admin pages ----------------

@router.get("/admin")
def admin_dashboard(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "admin/dashboard.html", base_ctx(request, db))


@router.get("/admin/products")
def admin_products(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "admin/products.html", base_ctx(request, db))


@router.get("/admin/categories")
def admin_categories(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "admin/categories.html", base_ctx(request, db))


@router.get("/admin/users")
def admin_users_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "admin/users.html", base_ctx(request, db))


@router.get("/admin/orders")
def admin_orders_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "admin/orders.html", base_ctx(request, db))


@router.get("/admin/reviews")
def admin_reviews_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "admin/reviews.html", base_ctx(request, db))


@router.get("/admin/inventory")
def admin_inventory_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "admin/inventory.html", base_ctx(request, db))


@router.get("/admin/messages")
def admin_messages_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "admin/messages.html", base_ctx(request, db))
