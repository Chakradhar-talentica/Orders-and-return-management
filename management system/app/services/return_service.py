from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime
from app.models.models import Order, Return, ReturnHistory, OrderStatus, ReturnStatus
from app.schemas.schemas import ReturnCreate
from app.core.return_state_machine import ReturnStateMachine
import uuid

class ReturnService:
    
    @staticmethod
    def create_return(db: Session, return_create: ReturnCreate) -> Return:
        """
        Create a new return request.
        Can only be created for DELIVERED orders.
        """
        order = db.query(Order).filter(Order.id == return_create.order_id).first()
        if not order:
            raise ValueError(f"Order {return_create.order_id} not found")
        
        if order.status != OrderStatus.DELIVERED:
            raise ValueError(
                f"Return can only be initiated for DELIVERED orders. "
                f"Current order status: {order.status}"
            )
        
        return_number = f"RET-{datetime.utcnow().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"
        
        return_obj = Return(
            return_number=return_number,
            order_id=return_create.order_id,
            reason=return_create.reason,
            status=ReturnStatus.REQUESTED,
            refund_amount=order.total_amount
        )
        
        db.add(return_obj)
        db.commit()
        db.refresh(return_obj)
        
        # Add initial history entry
        ReturnService._add_history(
            db, return_obj.id, None, ReturnStatus.REQUESTED, "Return requested"
        )
        
        return return_obj
    
    @staticmethod
    def get_return(db: Session, return_id: int) -> Return:
        """Get return by ID."""
        return db.query(Return).filter(Return.id == return_id).first()
    
    @staticmethod
    def get_return_by_number(db: Session, return_number: str) -> Return:
        """Get return by return number."""
        return db.query(Return).filter(Return.return_number == return_number).first()
    
    @staticmethod
    def list_returns(db: Session, skip: int = 0, limit: int = 10) -> list:
        """List all returns with pagination."""
        return db.query(Return).offset(skip).limit(limit).all()
    
    @staticmethod
    def list_returns_by_order(db: Session, order_id: int) -> list:
        """Get all returns for a specific order."""
        return db.query(Return).filter(Return.order_id == order_id).all()
    
    @staticmethod
    def approve_return(
        db: Session,
        return_id: int,
        approved_by: str,
        reason: str = None
    ) -> Return:
        """Approve a return request."""
        return_obj = ReturnService.get_return(db, return_id)
        if not return_obj:
            raise ValueError(f"Return {return_id} not found")
        
        if return_obj.status != ReturnStatus.REQUESTED:
            raise ValueError(
                f"Return can only be approved from REQUESTED status. "
                f"Current status: {return_obj.status}"
            )
        
        return_obj.status = ReturnStatus.APPROVED
        return_obj.approved_by = approved_by
        return_obj.approval_reason = reason or "Return approved"
        return_obj.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(return_obj)
        
        # Log state change
        ReturnService._add_history(
            db, return_id, ReturnStatus.REQUESTED, ReturnStatus.APPROVED,
            f"Approved by {approved_by}"
        )
        
        return return_obj
    
    @staticmethod
    def reject_return(
        db: Session,
        return_id: int,
        approved_by: str,
        reason: str = None
    ) -> Return:
        """Reject a return request."""
        return_obj = ReturnService.get_return(db, return_id)
        if not return_obj:
            raise ValueError(f"Return {return_id} not found")
        
        if return_obj.status != ReturnStatus.REQUESTED:
            raise ValueError(
                f"Return can only be rejected from REQUESTED status. "
                f"Current status: {return_obj.status}"
            )
        
        return_obj.status = ReturnStatus.REJECTED
        return_obj.approved_by = approved_by
        return_obj.approval_reason = reason or "Return rejected"
        return_obj.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(return_obj)
        
        # Log state change
        ReturnService._add_history(
            db, return_id, ReturnStatus.REQUESTED, ReturnStatus.REJECTED,
            f"Rejected by {approved_by}"
        )
        
        return return_obj
    
    @staticmethod
    def mark_return_in_transit(db: Session, return_id: int) -> Return:
        """Mark return as in transit."""
        return_obj = ReturnService.get_return(db, return_id)
        if not return_obj:
            raise ValueError(f"Return {return_id} not found")
        
        if return_obj.status != ReturnStatus.APPROVED:
            raise ValueError(
                f"Return can only be marked in transit from APPROVED status. "
                f"Current status: {return_obj.status}"
            )
        
        return_obj.status = ReturnStatus.IN_TRANSIT
        return_obj.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(return_obj)
        
        ReturnService._add_history(
            db, return_id, ReturnStatus.APPROVED, ReturnStatus.IN_TRANSIT,
            "Return shipment in transit"
        )
        
        return return_obj
    
    @staticmethod
    def mark_return_received(db: Session, return_id: int) -> Return:
        """Mark return as received at warehouse."""
        return_obj = ReturnService.get_return(db, return_id)
        if not return_obj:
            raise ValueError(f"Return {return_id} not found")
        
        if return_obj.status != ReturnStatus.IN_TRANSIT:
            raise ValueError(
                f"Return can only be marked received from IN_TRANSIT status. "
                f"Current status: {return_obj.status}"
            )
        
        return_obj.status = ReturnStatus.RECEIVED
        return_obj.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(return_obj)
        
        ReturnService._add_history(
            db, return_id, ReturnStatus.IN_TRANSIT, ReturnStatus.RECEIVED,
            "Return received at warehouse"
        )
        
        return return_obj
    
    @staticmethod
    def mark_return_completed(db: Session, return_id: int) -> Return:
        """Mark return as completed (refund processed)."""
        return_obj = ReturnService.get_return(db, return_id)
        if not return_obj:
            raise ValueError(f"Return {return_id} not found")
        
        if return_obj.status != ReturnStatus.RECEIVED:
            raise ValueError(
                f"Return can only be completed from RECEIVED status. "
                f"Current status: {return_obj.status}"
            )
        
        return_obj.status = ReturnStatus.COMPLETED
        return_obj.refund_processed_at = datetime.utcnow()
        return_obj.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(return_obj)
        
        ReturnService._add_history(
            db, return_id, ReturnStatus.RECEIVED, ReturnStatus.COMPLETED,
            "Refund processed successfully"
        )
        
        return return_obj
    
    @staticmethod
    def _add_history(
        db: Session,
        return_id: int,
        old_status: ReturnStatus,
        new_status: ReturnStatus,
        reason: str = None
    ) -> None:
        """Add an entry to return history for audit trail."""
        history = ReturnHistory(
            return_id=return_id,
            old_status=old_status,
            new_status=new_status,
            reason=reason,
            changed_at=datetime.utcnow()
        )
        db.add(history)
        db.commit()
    
    @staticmethod
    def get_return_history(db: Session, return_id: int) -> list:
        """Get return state change history."""
        return db.query(ReturnHistory).filter(
            ReturnHistory.return_id == return_id
        ).order_by(desc(ReturnHistory.changed_at)).all()

