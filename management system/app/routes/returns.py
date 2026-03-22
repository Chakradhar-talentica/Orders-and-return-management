from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.models import ReturnStatus
from app.schemas.schemas import ReturnCreate, ReturnResponse, ReturnApprove, ReturnReject
from app.services.return_service import ReturnService
from typing import List

router = APIRouter(prefix="/api/returns", tags=["returns"])

@router.post("", response_model=ReturnResponse)
def create_return(return_create: ReturnCreate, db: Session = Depends(get_db)):
    """Create a new return request for a delivered order."""
    try:
        return_obj = ReturnService.create_return(db, return_create)
        return return_obj
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{return_id}", response_model=ReturnResponse)
def get_return(return_id: int, db: Session = Depends(get_db)):
    """Get return details by ID."""
    return_obj = ReturnService.get_return(db, return_id)
    if not return_obj:
        raise HTTPException(status_code=404, detail="Return not found")
    return return_obj

@router.get("/number/{return_number}", response_model=ReturnResponse)
def get_return_by_number(return_number: str, db: Session = Depends(get_db)):
    """Get return details by return number."""
    return_obj = ReturnService.get_return_by_number(db, return_number)
    if not return_obj:
        raise HTTPException(status_code=404, detail="Return not found")
    return return_obj

@router.get("", response_model=List[ReturnResponse])
def list_returns(skip: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=100), db: Session = Depends(get_db)):
    """List all returns with pagination."""
    returns = ReturnService.list_returns(db, skip, limit)
    return returns

@router.get("/order/{order_id}", response_model=List[ReturnResponse])
def list_returns_by_order(order_id: int, db: Session = Depends(get_db)):
    """Get all returns for a specific order."""
    returns = ReturnService.list_returns_by_order(db, order_id)
    return returns

@router.put("/{return_id}/approve", response_model=ReturnResponse)
def approve_return(return_id: int, approval: ReturnApprove, db: Session = Depends(get_db)):
    """Approve a return request (REQUESTED -> APPROVED)."""
    try:
        return_obj = ReturnService.approve_return(
            db, return_id, approval.approved_by, approval.approval_reason
        )
        return return_obj
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{return_id}/reject", response_model=ReturnResponse)
def reject_return(return_id: int, rejection: ReturnReject, db: Session = Depends(get_db)):
    """Reject a return request (REQUESTED -> REJECTED)."""
    try:
        return_obj = ReturnService.reject_return(
            db, return_id, rejection.approved_by, rejection.approval_reason
        )
        return return_obj
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{return_id}/ship", response_model=ReturnResponse)
def ship_return(return_id: int, db: Session = Depends(get_db)):
    """Mark return as in transit (APPROVED -> IN_TRANSIT)."""
    try:
        return_obj = ReturnService.mark_return_in_transit(db, return_id)
        return return_obj
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{return_id}/receive", response_model=ReturnResponse)
def receive_return(return_id: int, db: Session = Depends(get_db)):
    """Mark return as received at warehouse (IN_TRANSIT -> RECEIVED)."""
    try:
        return_obj = ReturnService.mark_return_received(db, return_id)
        return return_obj
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{return_id}/complete", response_model=ReturnResponse)
def complete_return(return_id: int, db: Session = Depends(get_db)):
    """Mark return as completed and trigger refund processing (RECEIVED -> COMPLETED)."""
    try:
        return_obj = ReturnService.mark_return_completed(db, return_id)
        
        # Trigger background job for refund processing
        from app.tasks.refund_tasks import process_refund
        from app.services.order_service import OrderService
        
        order = OrderService.get_order(db, return_obj.order_id)
        process_refund.delay(
            return_obj.id,
            return_obj.return_number,
            return_obj.refund_amount,
            order.customer_email
        )
        
        return return_obj
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{return_id}/history", response_model=List[dict])
def get_return_history(return_id: int, db: Session = Depends(get_db)):
    """Get return state change history."""
    history = ReturnService.get_return_history(db, return_id)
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

