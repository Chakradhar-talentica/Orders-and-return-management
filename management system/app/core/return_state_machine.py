from transitions import Machine
from enum import Enum

class ReturnStatusEnum(str, Enum):
    REQUESTED = "REQUESTED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    IN_TRANSIT = "IN_TRANSIT"
    RECEIVED = "RECEIVED"
    COMPLETED = "COMPLETED"

class ReturnStateMachine:
    """
    State machine for managing Return lifecycle.
    
    State Flow:
    REQUESTED -> APPROVED -> IN_TRANSIT -> RECEIVED -> COMPLETED
    REQUESTED -> REJECTED
    """
    
    def __init__(self, initial_state=ReturnStatusEnum.REQUESTED):
        self.states = [state.value for state in ReturnStatusEnum]
        
        self.transitions = [
            # Approval/Rejection
            {'trigger': 'approve', 'source': ReturnStatusEnum.REQUESTED.value, 'dest': ReturnStatusEnum.APPROVED.value},
            {'trigger': 'reject', 'source': ReturnStatusEnum.REQUESTED.value, 'dest': ReturnStatusEnum.REJECTED.value},
            
            # Return shipment workflow
            {'trigger': 'ship_return', 'source': ReturnStatusEnum.APPROVED.value, 'dest': ReturnStatusEnum.IN_TRANSIT.value},
            {'trigger': 'receive_return', 'source': ReturnStatusEnum.IN_TRANSIT.value, 'dest': ReturnStatusEnum.RECEIVED.value},
            {'trigger': 'process_refund', 'source': ReturnStatusEnum.RECEIVED.value, 'dest': ReturnStatusEnum.COMPLETED.value},
        ]
        
        self.machine = Machine(
            model=self,
            states=self.states,
            transitions=self.transitions,
            initial=initial_state,
            auto_transitions=False
        )
    
    def can_transition(self, from_state, to_state):
        """Check if a transition is allowed."""
        for trans in self.transitions:
            if trans['source'] == from_state and trans['dest'] == to_state:
                return True
        return False
    
    @staticmethod
    def get_allowed_next_states(current_state):
        """Get all allowed next states from current state."""
        allowed = []
        transitions = [
            {'trigger': 'approve', 'source': ReturnStatusEnum.REQUESTED.value, 'dest': ReturnStatusEnum.APPROVED.value},
            {'trigger': 'reject', 'source': ReturnStatusEnum.REQUESTED.value, 'dest': ReturnStatusEnum.REJECTED.value},
            {'trigger': 'ship_return', 'source': ReturnStatusEnum.APPROVED.value, 'dest': ReturnStatusEnum.IN_TRANSIT.value},
            {'trigger': 'receive_return', 'source': ReturnStatusEnum.IN_TRANSIT.value, 'dest': ReturnStatusEnum.RECEIVED.value},
            {'trigger': 'process_refund', 'source': ReturnStatusEnum.RECEIVED.value, 'dest': ReturnStatusEnum.COMPLETED.value},
        ]
        
        for trans in transitions:
            if trans['source'] == current_state:
                allowed.append(trans['dest'])
        return allowed

