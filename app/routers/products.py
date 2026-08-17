import math
import os
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_

from app.database import get_db
from app.models.product import Product, Category, ProductImage
from app.schemas.product import ProductCreate, ProductUpdate, ProductOut, ProductListResponse
from app.dependencies.auth import get_current_admin
from app.utils.uploads import save_product_image

router = APIRouter(prefix="/api/products", tags=["Products"])


def _to_out(p: Product) -> ProductOut:
    return ProductOut(
        id=p.id, name=p.name, description=p.description, price=float(p.price),
        category_id=p.category_id, category=p.category.name if p.category else None,
        brand=p.brand, stock=p.stock, rating=float(p.rating), rating_count=p.rating_count,
        is_active=p.is_active, images=p.images, created_at=p.created_at,
    )


@router.get("", response_model=ProductListResponse)
def list_products(
    q: Optional[str] = None,
    category_id: Optional[int] = None,
    brand: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    min_rating: Optional[float] = None,
    in_stock: Optional[bool] = None,
    sort: Optional[str] = Query("newest", description="newest|price_asc|price_desc|rating|popular"),
    page: int = 1,
    page_size: int = 12,
    include_inactive: bool = False,
    db: Session = Depends(get_db),
):
    query = db.query(Product).options(joinedload(Product.images), joinedload(Product.category))
    if not include_inactive:
        query = query.filter(Product.is_active == True)  # noqa: E712
    if q:
        like = f"%{q}%"
        query = query.filter(or_(Product.name.ilike(like), Product.description.ilike(like), Product.brand.ilike(like)))
    if category_id:
        query = query.filter(Product.category_id == category_id)
    if brand:
        query = query.filter(Product.brand == brand)
    if min_price is not None:
        query = query.filter(Product.price >= min_price)
    if max_price is not None:
        query = query.filter(Product.price <= max_price)
    if min_rating is not None:
        query = query.filter(Product.rating >= min_rating)
    if in_stock is True:
        query = query.filter(Product.stock > 0)
    elif in_stock is False:
        query = query.filter(Product.stock == 0)

    if sort == "price_asc":
        query = query.order_by(Product.price.asc())
    elif sort == "price_desc":
        query = query.order_by(Product.price.desc())
    elif sort == "rating":
        query = query.order_by(Product.rating.desc())
    elif sort == "popular":
        query = query.order_by(Product.rating_count.desc())
    else:
        query = query.order_by(Product.created_at.desc())

    total = query.count()
    page = max(page, 1)
    page_size = max(min(page_size, 100), 1)
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    pages = max(math.ceil(total / page_size), 1)

    return ProductListResponse(
        items=[_to_out(p) for p in items], total=total, page=page, page_size=page_size, pages=pages
    )


@router.get("/brands")
def list_brands(db: Session = Depends(get_db)):
    rows = db.query(Product.brand).filter(Product.brand.isnot(None)).distinct().all()
    return sorted({r[0] for r in rows if r[0]})


@router.get("/{product_id}", response_model=ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = (
        db.query(Product)
        .options(joinedload(Product.images), joinedload(Product.category))
        .filter(Product.id == product_id)
        .first()
    )
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return _to_out(product)


@router.post("", response_model=ProductOut, status_code=201)
def create_product(payload: ProductCreate, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    category = db.query(Category).filter(Category.id == payload.category_id).first()
    if not category:
        raise HTTPException(status_code=400, detail="Invalid category")
    product = Product(**payload.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return _to_out(product)


@router.put("/{product_id}", response_model=ProductOut)
def update_product(product_id: int, payload: ProductUpdate, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(product, field, value)
    db.commit()
    db.refresh(product)
    return _to_out(product)


@router.delete("/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    db.delete(product)
    db.commit()
    return {"message": "Product deleted"}


@router.post("/{product_id}/images", response_model=ProductOut)
def upload_product_image(
    product_id: int,
    file: UploadFile = File(...),
    is_primary: bool = False,
    db: Session = Depends(get_db),
    _=Depends(get_current_admin),
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    path = save_product_image(file)

    if is_primary:
        # Replace behavior: uploading a new primary image removes any previous
        # images for this product, so the admin panel and storefront always
        # show the latest uploaded photo without stale/duplicate entries.
        old_images = list(product.images)
        for img in old_images:
            if img.image_path.startswith("/uploads/products/"):
                old_file_path = img.image_path.lstrip("/")
                if os.path.exists(old_file_path):
                    try:
                        os.remove(old_file_path)
                    except OSError:
                        pass
            db.delete(img)
        db.flush()

    image = ProductImage(product_id=product.id, image_path=path, is_primary=is_primary or not product.images)
    db.add(image)
    db.commit()
    db.refresh(product)
    return _to_out(product)
uvi
@router.delete("/{product_id}/images/{image_id}")
def delete_product_image(product_id: int, image_id: int, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    image = db.query(ProductImage).filter(ProductImage.id == image_id, ProductImage.product_id == product_id).first()
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")
    db.delete(image)
    db.commit()
    return {"message": "Image deleted"}
