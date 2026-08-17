from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


class CheckoutRequest(BaseModel):
    full_name: str
    phone: str
    address_line: str
    city: str
    state: str
    pincode: str
    payment_method: str = "Cash on Delivery"


class OrderItemOut(BaseModel):
    id: int
    product_id: int
    product_name: str
    unit_price: float
    quantity: int

    class Config:
        from_attributes = True


class OrderOut(BaseModel):
    id: int
    user_id: int
    total_amount: float
    full_name: str
    phone: str
    address_line: str
    city: str
    state: str
    pincode: str
    payment_method: str
    status: str
    created_at: datetime
    items: List[OrderItemOut] = []

    class Config:
        from_attributes = True


class OrderStatusUpdate(BaseModel):
    status: str
