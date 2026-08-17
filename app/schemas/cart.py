from typing import List, Optional
from pydantic import BaseModel


class CartItemAdd(BaseModel):
    product_id: int
    quantity: int = 1


class CartItemUpdate(BaseModel):
    quantity: int


class CartItemOut(BaseModel):
    id: int
    product_id: int
    name: str
    price: float
    image: Optional[str] = None
    quantity: int
    stock: int
    subtotal: float


class CartOut(BaseModel):
    items: List[CartItemOut]
    total: float
    item_count: int
