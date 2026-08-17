from typing import Optional
from pydantic import BaseModel, Field


class AddressCreate(BaseModel):
    full_name: str
    phone: str
    line1: str
    city: str
    state: str
    pincode: str = Field(..., min_length=4, max_length=10)
    is_default: bool = False


class AddressUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    line1: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    is_default: Optional[bool] = None


class AddressOut(BaseModel):
    id: int
    full_name: str
    phone: str
    line1: str
    city: str
    state: str
    pincode: str
    is_default: bool

    class Config:
        from_attributes = True
