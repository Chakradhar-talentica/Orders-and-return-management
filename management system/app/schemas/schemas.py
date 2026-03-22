from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, EmailStr

class OrderStatus(str, Enum):
    PENDING_PAYMENT = "PENDING_PAYMENT"
    PAID = "PAID"
    PROCESSING_IN_WAREHOUSE = "PROCESSING_IN_WAREHOUSE"
    SHIPPED = "SHIPPED"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"

class ReturnStatus(str, Enum):
    REQUESTED = "REQUESTED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    IN_TRANSIT = "IN_TRANSIT"
    RECEIVED = "RECEIVED"
    COMPLETED = "COMPLETED"

# Order Schemas
class OrderCreate(BaseModel):
    customer_name: str
    customer_email: str
    customer_address: str
    product_name: str
    product_price: float
    quantity: int = 1

class OrderUpdate(BaseModel):
    customer_name: Optional[str] = None
    customer_email: Optional[str] = None
    customer_address: Optional[str] = None

class OrderHistoryResponse(BaseModel):
    id: int
    old_status: Optional[str]
    new_status: str
    reason: Optional[str]
    changed_at: datetime

    class Config:
        from_attributes = True

class OrderResponse(BaseModel):
    id: int
    order_number: str
    customer_name: str
    customer_email: str
    customer_address: str
    product_name: str
    product_price: float
    quantity: int
    total_amount: float
    status: OrderStatus
    created_at: datetime
    updated_at: datetime
    history: list[OrderHistoryResponse] = []

    class Config:
        from_attributes = True

# Return Schemas
class ReturnCreate(BaseModel):
    order_id: int
    reason: str

class ReturnApprove(BaseModel):
    approved_by: str
    approval_reason: str

class ReturnReject(BaseModel):
    approved_by: str
    approval_reason: str

class ReturnHistoryResponse(BaseModel):
    id: int
    old_status: Optional[str]
    new_status: str
    reason: Optional[str]
    changed_at: datetime

    class Config:
        from_attributes = True

class ReturnResponse(BaseModel):
    id: int
    return_number: str
    order_id: int
    reason: str
    status: ReturnStatus
    approved_by: Optional[str]
    approval_reason: Optional[str]
    refund_amount: float
    refund_processed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    history: list[ReturnHistoryResponse] = []

    class Config:
        from_attributes = True

