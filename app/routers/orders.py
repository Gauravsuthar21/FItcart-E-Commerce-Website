from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.user import User
from app.models.cart import Cart
from app.models.order import Order, OrderItem, OrderStatus
from app.schemas.order import CheckoutRequest, OrderOut, OrderStatusUpdate
from app.dependencies.auth import get_current_user, get_current_admin

router = APIRouter(prefix="/api/orders", tags=["Orders"])


@router.post("/checkout", response_model=OrderOut, status_code=201)
def checkout(payload: CheckoutRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    cart = db.query(Cart).filter(Cart.user_id == current_user.id).first()
    if not cart or not cart.items:
        raise HTTPException(status_code=400, detail="Your cart is empty")

    # validate stock for all items first
    for item in cart.items:
        if item.product.stock < item.quantity:
            raise HTTPException(status_code=400, detail=f"'{item.product.name}' has only {item.product.stock} in stock")

    total = sum(float(item.product.price) * item.quantity for item in cart.items)

    order = Order(
        user_id=current_user.id,
        total_amount=total,
        full_name=payload.full_name,
        phone=payload.phone,
        address_line=payload.address_line,
        city=payload.city,
        state=payload.state,
        pincode=payload.pincode,
        payment_method=payload.payment_method,
        status=OrderStatus.PENDING,
    )
    db.add(order)
    db.flush()

    for item in cart.items:
        db.add(OrderItem(
            order_id=order.id, product_id=item.product_id, product_name=item.product.name,
            unit_price=item.product.price, quantity=item.quantity,
        ))
        item.product.stock -= item.quantity  # decrease stock
        db.delete(item)

    db.commit()
    db.refresh(order)
    return order


@router.get("/my", response_model=list[OrderOut])
def my_orders(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return (
        db.query(Order)
        .options(joinedload(Order.items))
        .filter(Order.user_id == current_user.id)
        .order_by(Order.created_at.desc())
        .all()
    )


@router.get("/{order_id}", response_model=OrderOut)
def get_order(order_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    order = db.query(Order).options(joinedload(Order.items)).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if order.user_id != current_user.id and current_user.role.name != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    return order


@router.post("/{order_id}/cancel", response_model=OrderOut)
def cancel_order(order_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    order = db.query(Order).options(joinedload(Order.items)).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if order.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if order.status in (OrderStatus.SHIPPED, OrderStatus.DELIVERED, OrderStatus.CANCELLED):
        raise HTTPException(status_code=400, detail=f"Cannot cancel an order that is {order.status.value}")
    for item in order.items:
        item.product.stock += item.quantity  # restock
    order.status = OrderStatus.CANCELLED
    db.commit()
    db.refresh(order)
    return order


# ---------- Admin ----------

@router.get("", response_model=list[OrderOut])
def admin_list_orders(
    status_filter: str = None,
    q: str = None,
    db: Session = Depends(get_db),
    _=Depends(get_current_admin),
):
    query = db.query(Order).options(joinedload(Order.items)).order_by(Order.created_at.desc())
    if status_filter:
        query = query.filter(Order.status == status_filter)
    if q:
        like = f"%{q}%"
        query = query.filter(Order.full_name.ilike(like) | Order.phone.ilike(like))
    return query.all()


@router.put("/{order_id}/status", response_model=OrderOut)
def update_order_status(order_id: int, payload: OrderStatusUpdate, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    order = db.query(Order).options(joinedload(Order.items)).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    valid_statuses = [s.value for s in OrderStatus]
    if payload.status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of {valid_statuses}")

    if payload.status == OrderStatus.CANCELLED.value and order.status != OrderStatus.CANCELLED:
        for item in order.items:
            item.product.stock += item.quantity

    order.status = payload.status
    db.commit()
    db.refresh(order)
    return order
