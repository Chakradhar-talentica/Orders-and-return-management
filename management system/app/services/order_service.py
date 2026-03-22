from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime
from app.models.models import Order, OrderHistory, OrderStatus
from app.schemas.schemas import OrderCreate
from app.core.order_state_machine import OrderStateMachine
import uuid

class OrderService:
    
    @staticmethod
    def create_order(db: Session, order_create: OrderCreate) -> Order:
        """Create a new order."""
        total_amount = order_create.product_price * order_create.quantity
        order_number = f"ORD-{datetime.utcnow().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"
        
        order = Order(
            order_number=order_number,
            customer_name=order_create.customer_name,
            customer_email=order_create.customer_email,
            customer_address=order_create.customer_address,
            product_name=order_create.product_name,
            product_price=order_create.product_price,
            quantity=order_create.quantity,
            total_amount=total_amount,
            status=OrderStatus.PENDING_PAYMENT
        )
        
        db.add(order)
        db.commit()
        db.refresh(order)
        
        # Add initial history entry
        OrderService._add_history(
            db, order.id, None, OrderStatus.PENDING_PAYMENT, "Order created"
        )
        
        return order
    
    @staticmethod
    def get_order(db: Session, order_id: int) -> Order:
        """Get order by ID."""
        return db.query(Order).filter(Order.id == order_id).first()
    
    @staticmethod
    def get_order_by_number(db: Session, order_number: str) -> Order:
        """Get order by order number."""
        return db.query(Order).filter(Order.order_number == order_number).first()
    
    @staticmethod
    def list_orders(db: Session, skip: int = 0, limit: int = 10) -> list:
        """List all orders with pagination."""
        return db.query(Order).offset(skip).limit(limit).all()
    
    @staticmethod
    def update_order_status(
        db: Session,
        order_id: int,
        new_status: OrderStatus,
        reason: str = None
    ) -> Order:
        """
        Update order status with validation.
        Uses state machine to ensure valid transitions.
        """
        order = OrderService.get_order(db, order_id)
        if not order:
            raise ValueError(f"Order {order_id} not found")
        
        # Validate transition
        sm = OrderStateMachine()
        if not sm.can_transition(order.status.value, new_status.value):
            raise ValueError(
                f"Cannot transition from {order.status} to {new_status}. "
                f"Allowed states: {OrderStateMachine.get_allowed_next_states(order.status.value)}"
            )
        
        old_status = order.status
        order.status = new_status
        order.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(order)
        
        # Log state change
        OrderService._add_history(db, order_id, old_status, new_status, reason)
        
        return order
    
    @staticmethod
    def cancel_order(db: Session, order_id: int, reason: str = None) -> Order:
        """Cancel an order if it's in allowed state."""
        order = OrderService.get_order(db, order_id)
        if not order:
            raise ValueError(f"Order {order_id} not found")
        
        if order.status not in [OrderStatus.PENDING_PAYMENT, OrderStatus.PAID]:
            raise ValueError(
                f"Order cannot be cancelled from {order.status} status"
            )
        
        return OrderService.update_order_status(
            db, order_id, OrderStatus.CANCELLED, reason or "Order cancelled by user"
        )
    
    @staticmethod
    def _add_history(
        db: Session,
        order_id: int,
        old_status: OrderStatus,
        new_status: OrderStatus,
        reason: str = None
    ) -> None:
        """Add an entry to order history for audit trail."""
        history = OrderHistory(
            order_id=order_id,
            old_status=old_status,
            new_status=new_status,
            reason=reason,
            changed_at=datetime.utcnow()
        )
        db.add(history)
        db.commit()
    
    @staticmethod
    def get_order_history(db: Session, order_id: int) -> list:
        """Get order state change history."""
        return db.query(OrderHistory).filter(
            OrderHistory.order_id == order_id
        ).order_by(desc(OrderHistory.changed_at)).all()

