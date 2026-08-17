from datetime import datetime, timedelta
from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.product import Product
from app.models.order import Order, OrderItem, OrderStatus
from app.dependencies.auth import get_current_admin

router = APIRouter(prefix="/api/admin/analytics", tags=["Admin - Analytics"])


@router.get("/overview")
def overview(db: Session = Depends(get_db), _=Depends(get_current_admin)):
    total_users = db.query(func.count(User.id)).scalar() or 0
    total_products = db.query(func.count(Product.id)).scalar() or 0
    total_orders = db.query(func.count(Order.id)).scalar() or 0
    total_revenue = (
        db.query(func.coalesce(func.sum(Order.total_amount), 0))
        .filter(Order.status != OrderStatus.CANCELLED)
        .scalar()
        or 0
    )
    pending_orders = db.query(func.count(Order.id)).filter(Order.status == OrderStatus.PENDING).scalar() or 0
    low_stock = db.query(func.count(Product.id)).filter(Product.stock > 0, Product.stock <= 5).scalar() or 0
    out_of_stock = db.query(func.count(Product.id)).filter(Product.stock == 0).scalar() or 0

    return {
        "total_users": total_users,
        "total_products": total_products,
        "total_orders": total_orders,
        "total_revenue": float(total_revenue),
        "pending_orders": pending_orders,
        "low_stock_products": low_stock,
        "out_of_stock_products": out_of_stock,
    }


@router.get("/daily-sales")
def daily_sales(days: int = 14, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    since = datetime.utcnow() - timedelta(days=days)
    rows = (
        db.query(func.date(Order.created_at).label("day"), func.coalesce(func.sum(Order.total_amount), 0).label("total"))
        .filter(Order.created_at >= since, Order.status != OrderStatus.CANCELLED)
        .group_by(func.date(Order.created_at))
        .order_by(func.date(Order.created_at))
        .all()
    )
    return [{"date": str(r.day), "total": float(r.total)} for r in rows]


@router.get("/monthly-sales")
def monthly_sales(months: int = 6, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    since = datetime.utcnow() - timedelta(days=months * 31)
    rows = (
        db.query(
            func.date_format(Order.created_at, "%Y-%m").label("month"),
            func.coalesce(func.sum(Order.total_amount), 0).label("total"),
        )
        .filter(Order.created_at >= since, Order.status != OrderStatus.CANCELLED)
        .group_by("month")
        .order_by("month")
        .all()
    )
    return [{"month": r.month, "total": float(r.total)} for r in rows]


@router.get("/best-selling-products")
def best_selling_products(limit: int = 8, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    rows = (
        db.query(OrderItem.product_name, func.sum(OrderItem.quantity).label("qty"))
        .join(Order, Order.id == OrderItem.order_id)
        .filter(Order.status != OrderStatus.CANCELLED)
        .group_by(OrderItem.product_name)
        .order_by(func.sum(OrderItem.quantity).desc())
        .limit(limit)
        .all()
    )
    return [{"product": r.product_name, "quantity_sold": int(r.qty)} for r in rows]


@router.get("/revenue")
def revenue(db: Session = Depends(get_db), _=Depends(get_current_admin)):
    rows = (
        db.query(Product.category_id, func.coalesce(func.sum(OrderItem.unit_price * OrderItem.quantity), 0).label("rev"))
        .join(OrderItem, OrderItem.product_id == Product.id)
        .join(Order, Order.id == OrderItem.order_id)
        .filter(Order.status != OrderStatus.CANCELLED)
        .group_by(Product.category_id)
        .all()
    )
    from app.models.product import Category
    cat_map = {c.id: c.name for c in db.query(Category).all()}
    return [{"category": cat_map.get(r.category_id, "Unknown"), "revenue": float(r.rev)} for r in rows]


@router.get("/new-users")
def new_users(days: int = 14, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    since = datetime.utcnow() - timedelta(days=days)
    rows = (
        db.query(func.date(User.created_at).label("day"), func.count(User.id).label("count"))
        .filter(User.created_at >= since)
        .group_by(func.date(User.created_at))
        .order_by(func.date(User.created_at))
        .all()
    )
    return [{"date": str(r.day), "count": int(r.count)} for r in rows]


@router.get("/orders-by-status")
def orders_by_status(db: Session = Depends(get_db), _=Depends(get_current_admin)):
    rows = db.query(Order.status, func.count(Order.id)).group_by(Order.status).all()
    return [{"status": s.value if hasattr(s, "value") else s, "count": c} for s, c in rows]
