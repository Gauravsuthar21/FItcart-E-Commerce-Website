from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.wishlist import Wishlist, WishlistItem
from app.models.cart import Cart, CartItem
from app.models.product import Product
from app.schemas.wishlist import WishlistItemAdd, WishlistOut, WishlistItemOut
from app.dependencies.auth import get_current_user

router = APIRouter(prefix="/api/wishlist", tags=["Wishlist"])


def _get_or_create_wishlist(db: Session, user: User) -> Wishlist:
    wl = db.query(Wishlist).filter(Wishlist.user_id == user.id).first()
    if not wl:
        wl = Wishlist(user_id=user.id)
        db.add(wl)
        db.commit()
        db.refresh(wl)
    return wl


def _wl_out(wl: Wishlist) -> WishlistOut:
    items = []
    for it in wl.items:
        primary_img = next((i.image_path for i in it.product.images if i.is_primary), None)
        if not primary_img and it.product.images:
            primary_img = it.product.images[0].image_path
        items.append(WishlistItemOut(
            id=it.id, product_id=it.product_id, name=it.product.name,
            price=float(it.product.price), image=primary_img, stock=it.product.stock,
        ))
    return WishlistOut(items=items)


@router.get("", response_model=WishlistOut)
def get_wishlist(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    wl = _get_or_create_wishlist(db, current_user)
    return _wl_out(wl)


@router.post("/items", response_model=WishlistOut)
def add_item(payload: WishlistItemAdd, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == payload.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    wl = _get_or_create_wishlist(db, current_user)
    exists = db.query(WishlistItem).filter(WishlistItem.wishlist_id == wl.id, WishlistItem.product_id == product.id).first()
    if not exists:
        db.add(WishlistItem(wishlist_id=wl.id, product_id=product.id))
        db.commit()
    db.refresh(wl)
    return _wl_out(wl)


@router.delete("/items/{product_id}", response_model=WishlistOut)
def remove_item(product_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    wl = _get_or_create_wishlist(db, current_user)
    item = db.query(WishlistItem).filter(WishlistItem.wishlist_id == wl.id, WishlistItem.product_id == product_id).first()
    if item:
        db.delete(item)
        db.commit()
    db.refresh(wl)
    return _wl_out(wl)


@router.post("/items/{product_id}/move-to-cart", response_model=WishlistOut)
def move_to_cart(product_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    if product.stock < 1:
        raise HTTPException(status_code=400, detail="Product is out of stock")

    cart = db.query(Cart).filter(Cart.user_id == current_user.id).first()
    if not cart:
        cart = Cart(user_id=current_user.id)
        db.add(cart)
        db.commit()
        db.refresh(cart)

    item = db.query(CartItem).filter(CartItem.cart_id == cart.id, CartItem.product_id == product.id).first()
    if item:
        item.quantity += 1
    else:
        db.add(CartItem(cart_id=cart.id, product_id=product.id, quantity=1))

    wl = _get_or_create_wishlist(db, current_user)
    wl_item = db.query(WishlistItem).filter(WishlistItem.wishlist_id == wl.id, WishlistItem.product_id == product_id).first()
    if wl_item:
        db.delete(wl_item)
    db.commit()
    db.refresh(wl)
    return _wl_out(wl)
