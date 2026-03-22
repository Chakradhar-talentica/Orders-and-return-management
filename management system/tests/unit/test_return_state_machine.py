import pytest
from app.core.return_state_machine import ReturnStateMachine, ReturnStatusEnum

def test_return_state_machine_initial_state():
    """Test that return state machine initializes with correct initial state."""
    sm = ReturnStateMachine()
    assert sm.state == ReturnStatusEnum.REQUESTED.value

def test_return_valid_approval_flow():
    """Test valid return approval workflow."""
    sm = ReturnStateMachine()
    assert sm.can_transition(ReturnStatusEnum.REQUESTED.value, ReturnStatusEnum.APPROVED.value)
    assert sm.can_transition(ReturnStatusEnum.APPROVED.value, ReturnStatusEnum.IN_TRANSIT.value)
    assert sm.can_transition(ReturnStatusEnum.IN_TRANSIT.value, ReturnStatusEnum.RECEIVED.value)
    assert sm.can_transition(ReturnStatusEnum.RECEIVED.value, ReturnStatusEnum.COMPLETED.value)

def test_return_rejection_flow():
    """Test return rejection workflow."""
    sm = ReturnStateMachine()
    assert sm.can_transition(ReturnStatusEnum.REQUESTED.value, ReturnStatusEnum.REJECTED.value)

def test_return_invalid_transitions():
    """Test invalid return state transitions."""
    sm = ReturnStateMachine()
    assert not sm.can_transition(ReturnStatusEnum.APPROVED.value, ReturnStatusEnum.REQUESTED.value)
    assert not sm.can_transition(ReturnStatusEnum.RECEIVED.value, ReturnStatusEnum.APPROVED.value)
    assert not sm.can_transition(ReturnStatusEnum.REJECTED.value, ReturnStatusEnum.APPROVED.value)
    assert not sm.can_transition(ReturnStatusEnum.COMPLETED.value, ReturnStatusEnum.RECEIVED.value)

def test_return_no_transition_from_rejected():
    """Test that rejected returns cannot transition to other states."""
    sm = ReturnStateMachine()
    assert not sm.can_transition(ReturnStatusEnum.REJECTED.value, ReturnStatusEnum.APPROVED.value)
    assert not sm.can_transition(ReturnStatusEnum.REJECTED.value, ReturnStatusEnum.IN_TRANSIT.value)

def test_return_get_allowed_next_states():
    """Test getting allowed next states from current state."""
    allowed = ReturnStateMachine.get_allowed_next_states(ReturnStatusEnum.REQUESTED.value)
    assert ReturnStatusEnum.APPROVED.value in allowed
    assert ReturnStatusEnum.REJECTED.value in allowed
    assert len(allowed) == 2
    
    allowed = ReturnStateMachine.get_allowed_next_states(ReturnStatusEnum.APPROVED.value)
    assert ReturnStatusEnum.IN_TRANSIT.value in allowed
    assert len(allowed) == 1
    
    allowed = ReturnStateMachine.get_allowed_next_states(ReturnStatusEnum.IN_TRANSIT.value)
    assert ReturnStatusEnum.RECEIVED.value in allowed
    assert len(allowed) == 1

