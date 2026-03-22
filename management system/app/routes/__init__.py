from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.models import OrderStatus
from app.schemas.schemas import OrderCreate, OrderResponse, OrderUpdate
from app.services.order_service import OrderService
from typing import List

router = APIRouter(prefix="/api/orders", tags=["orders"])

@router.post("", response_model=OrderResponse)
def create_order(order_create: OrderCreate, db: Session = Depends(get_db)):
    """Create a new order."""
    try:
        order = OrderService.create_order(db, order_create)
        return order
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{order_id}", response_model=OrderResponse)
def get_order(order_id: int, db: Session = Depends(get_db)):
    """Get order details by ID."""
    order = OrderService.get_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@router.get("/number/{order_number}", response_model=OrderResponse)
def get_order_by_number(order_number: str, db: Session = Depends(get_db)):
    """Get order details by order number."""
    order = OrderService.get_order_by_number(db, order_number)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@router.get("", response_model=List[OrderResponse])
def list_orders(skip: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=100), db: Session = Depends(get_db)):
    """List all orders with pagination."""
    orders = OrderService.list_orders(db, skip, limit)
    return orders

@router.put("/{order_id}/pay", response_model=OrderResponse)
def pay_order(order_id: int, db: Session = Depends(get_db)):
    """Mark order as paid (PENDING_PAYMENT -> PAID)."""
    try:
        order = OrderService.update_order_status(db, order_id, OrderStatus.PAID, "Payment received")
        return order
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{order_id}/process", response_model=OrderResponse)
def process_order(order_id: int, db: Session = Depends(get_db)):
    """Mark order as processing in warehouse (PAID -> PROCESSING_IN_WAREHOUSE)."""
    try:
        order = OrderService.update_order_status(db, order_id, OrderStatus.PROCESSING_IN_WAREHOUSE, "Order being processed")
        return order
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{order_id}/ship", response_model=OrderResponse)
def ship_order(order_id: int, db: Session = Depends(get_db)):
    """Mark order as shipped and trigger invoice generation (PROCESSING_IN_WAREHOUSE -> SHIPPED)."""
    try:
        order = OrderService.update_order_status(db, order_id, OrderStatus.SHIPPED, "Order shipped")
        
        # Trigger background job for invoice generation
        from app.tasks.invoice_tasks import generate_invoice_pdf
        generate_invoice_pdf.delay(
            order.id,
            order.order_number,
            order.customer_name,
            order.product_name,
            order.quantity,
            order.total_amount
        )
        
        return order
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{order_id}/deliver", response_model=OrderResponse)
def deliver_order(order_id: int, db: Session = Depends(get_db)):
    """Mark order as delivered (SHIPPED -> DELIVERED)."""
    try:
        order = OrderService.update_order_status(db, order_id, OrderStatus.DELIVERED, "Order delivered")
        return order
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{order_id}/cancel", response_model=OrderResponse)
def cancel_order(order_id: int, reason: str = Query(None), db: Session = Depends(get_db)):
    """Cancel an order."""
    try:
        order = OrderService.cancel_order(db, order_id, reason)
        return order
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{order_id}/history", response_model=List[dict])
def get_order_history(order_id: int, db: Session = Depends(get_db)):
    """Get order state change history."""
    history = OrderService.get_order_history(db, order_id)
    if not history:
        raise HTTPException(status_code=404, detail="No history found")
    return [
        {
            "id": h.id,
            "old_status": h.old_status.value if h.old_status else None,
            "new_status": h.new_status.value,
            "reason": h.reason,
            "changed_at": h.changed_at.isoformat()
        }
        for h in history
    ]

