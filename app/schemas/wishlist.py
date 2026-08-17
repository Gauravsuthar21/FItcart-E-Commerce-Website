from typing import List, Optional
from pydantic import BaseModel


class WishlistItemAdd(BaseModel):
    product_id: int


class WishlistItemOut(BaseModel):
    id: int
    product_id: int
    name: str
    price: float
    image: Optional[str] = None
    stock: int


class WishlistOut(BaseModel):
    items: List[WishlistItemOut]
