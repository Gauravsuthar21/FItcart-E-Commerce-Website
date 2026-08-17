from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.user import User
from app.models.cart import Cart, CartItem
from app.models.product import Product
from app.schemas.cart import CartItemAdd, CartItemUpdate, CartOut, CartItemOut
from app.dependencies.auth import get_current_user

router = APIRouter(prefix="/api/cart", tags=["Cart"])


def _get_or_create_cart(db: Session, user: User) -> Cart:
    cart = db.query(Cart).filter(Cart.user_id == user.id).first()
    if not cart:
        cart = Cart(user_id=user.id)
        db.add(cart)
        db.commit()
        db.refresh(cart)
    return cart


def _cart_out(cart: Cart) -> CartOut:
    items = []
    total = 0.0
    for it in cart.items:
        primary_img = next((i.image_path for i in it.product.images if i.is_primary), None)
        if not primary_img and it.product.images:
            primary_img = it.product.images[0].image_path
        subtotal = float(it.product.price) * it.quantity
        total += subtotal
        items.append(CartItemOut(
            id=it.id, product_id=it.product_id, name=it.product.name,
            price=float(it.product.price), image=primary_img, quantity=it.quantity,
            stock=it.product.stock, subtotal=subtotal,
        ))
    return CartOut(items=items, total=total, item_count=sum(i.quantity for i in items))


@router.get("", response_model=CartOut)
def get_cart(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    cart = _get_or_create_cart(db, current_user)
    return _cart_out(cart)


@router.post("/items", response_model=CartOut)
def add_item(payload: CartItemAdd, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == payload.product_id, Product.is_active == True).first()  # noqa: E712
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    if payload.quantity < 1:
        raise HTTPException(status_code=400, detail="Quantity must be at least 1")
    if product.stock < payload.quantity:
        raise HTTPException(status_code=400, detail=f"Only {product.stock} items in stock")

    cart = _get_or_create_cart(db, current_user)
    item = db.query(CartItem).filter(CartItem.cart_id == cart.id, CartItem.product_id == product.id).first()
    if item:
        new_qty = item.quantity + payload.quantity
        if new_qty > product.stock:
            raise HTTPException(status_code=400, detail=f"Only {product.stock} items in stock")
        item.quantity = new_qty
    else:
        item = CartItem(cart_id=cart.id, product_id=product.id, quantity=payload.quantity)
        db.add(item)
    db.commit()
    db.refresh(cart)
    return _cart_out(cart)


@router.put("/items/{item_id}", response_model=CartOut)
def update_item(item_id: int, payload: CartItemUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    cart = _get_or_create_cart(db, current_user)
    item = db.query(CartItem).filter(CartItem.id == item_id, CartItem.cart_id == cart.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found")
    if payload.quantity < 1:
        raise HTTPException(status_code=400, detail="Quantity must be at least 1")
    if payload.quantity > item.product.stock:
        raise HTTPException(status_code=400, detail=f"Only {item.product.stock} items in stock")
    item.quantity = payload.quantity
    db.commit()
    db.refresh(cart)
    return _cart_out(cart)


@router.delete("/items/{item_id}", response_model=CartOut)
def remove_item(item_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    cart = _get_or_create_cart(db, current_user)
    item = db.query(CartItem).filter(CartItem.id == item_id, CartItem.cart_id == cart.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found")
    db.delete(item)
    db.commit()
    db.refresh(cart)
    return _cart_out(cart)


@router.delete("", response_model=CartOut)
def clear_cart(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    cart = _get_or_create_cart(db, current_user)
    for item in list(cart.items):
        db.delete(item)
    db.commit()
    db.refresh(cart)
    return _cart_out(cart)
