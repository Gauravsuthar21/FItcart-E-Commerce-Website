from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.product import Product
from app.schemas.product import ProductOut
from app.dependencies.auth import get_current_admin
from app.routers.products import _to_out

router = APIRouter(prefix="/api/admin/inventory", tags=["Admin - Inventory"])


@router.get("/low-stock", response_model=list[ProductOut])
def low_stock(threshold: int = 5, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    products = (
        db.query(Product)
        .options(joinedload(Product.images), joinedload(Product.category))
        .filter(Product.stock > 0, Product.stock <= threshold)
        .order_by(Product.stock.asc())
        .all()
    )
    return [_to_out(p) for p in products]


@router.get("/out-of-stock", response_model=list[ProductOut])
def out_of_stock(db: Session = Depends(get_db), _=Depends(get_current_admin)):
    products = (
        db.query(Product)
        .options(joinedload(Product.images), joinedload(Product.category))
        .filter(Product.stock == 0)
        .all()
    )
    return [_to_out(p) for p in products]
