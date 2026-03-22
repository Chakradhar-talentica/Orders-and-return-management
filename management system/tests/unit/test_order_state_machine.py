import pytest
from app.core.order_state_machine import OrderStateMachine, OrderStatusEnum

def test_order_state_machine_initial_state():
    """Test that order state machine initializes with correct initial state."""
    sm = OrderStateMachine()
    assert sm.state == OrderStatusEnum.PENDING_PAYMENT.value

def test_order_valid_transitions():
    """Test valid order state transitions."""
    sm = OrderStateMachine()
    assert sm.can_transition(OrderStatusEnum.PENDING_PAYMENT.value, OrderStatusEnum.PAID.value)
    assert sm.can_transition(OrderStatusEnum.PAID.value, OrderStatusEnum.PROCESSING_IN_WAREHOUSE.value)
    assert sm.can_transition(OrderStatusEnum.PROCESSING_IN_WAREHOUSE.value, OrderStatusEnum.SHIPPED.value)
    assert sm.can_transition(OrderStatusEnum.SHIPPED.value, OrderStatusEnum.DELIVERED.value)

def test_order_invalid_transitions():
    """Test invalid order state transitions."""
    sm = OrderStateMachine()
    assert not sm.can_transition(OrderStatusEnum.PAID.value, OrderStatusEnum.PENDING_PAYMENT.value)
    assert not sm.can_transition(OrderStatusEnum.PROCESSING_IN_WAREHOUSE.value, OrderStatusEnum.PENDING_PAYMENT.value)
    assert not sm.can_transition(OrderStatusEnum.DELIVERED.value, OrderStatusEnum.PROCESSING_IN_WAREHOUSE.value)

def test_order_cancellation_from_pending():
    """Test order can be cancelled from PENDING_PAYMENT state."""
    sm = OrderStateMachine()
    assert sm.can_transition(OrderStatusEnum.PENDING_PAYMENT.value, OrderStatusEnum.CANCELLED.value)

def test_order_cancellation_from_paid():
    """Test order can be cancelled from PAID state."""
    sm = OrderStateMachine()
    assert sm.can_transition(OrderStatusEnum.PAID.value, OrderStatusEnum.CANCELLED.value)

def test_order_cannot_cancel_from_shipped():
    """Test order cannot be cancelled from SHIPPED state."""
    sm = OrderStateMachine()
    assert not sm.can_transition(OrderStatusEnum.SHIPPED.value, OrderStatusEnum.CANCELLED.value)

def test_order_get_allowed_next_states():
    """Test getting allowed next states from current state."""
    allowed = OrderStateMachine.get_allowed_next_states(OrderStatusEnum.PENDING_PAYMENT.value)
    assert OrderStatusEnum.PAID.value in allowed
    assert OrderStatusEnum.CANCELLED.value in allowed
    assert len(allowed) == 2
    
    allowed = OrderStateMachine.get_allowed_next_states(OrderStatusEnum.PAID.value)
    assert OrderStatusEnum.PROCESSING_IN_WAREHOUSE.value in allowed
    assert OrderStatusEnum.CANCELLED.value in allowed
    assert len(allowed) == 2

