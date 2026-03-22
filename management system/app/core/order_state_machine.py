from transitions import Machine
from enum import Enum

class OrderStatusEnum(str, Enum):
    PENDING_PAYMENT = "PENDING_PAYMENT"
    PAID = "PAID"
    PROCESSING_IN_WAREHOUSE = "PROCESSING_IN_WAREHOUSE"
    SHIPPED = "SHIPPED"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"

class OrderStateMachine:
    """
    State machine for managing Order lifecycle.
    
    State Flow:
    PENDING_PAYMENT -> PAID -> PROCESSING_IN_WAREHOUSE -> SHIPPED -> DELIVERED
    PENDING_PAYMENT -> CANCELLED
    PAID -> CANCELLED
    """
    
    def __init__(self, initial_state=OrderStatusEnum.PENDING_PAYMENT):
        self.states = [state.value for state in OrderStatusEnum]
        
        self.transitions = [
            # Normal workflow
            {'trigger': 'pay', 'source': OrderStatusEnum.PENDING_PAYMENT.value, 'dest': OrderStatusEnum.PAID.value},
            {'trigger': 'process', 'source': OrderStatusEnum.PAID.value, 'dest': OrderStatusEnum.PROCESSING_IN_WAREHOUSE.value},
            {'trigger': 'ship', 'source': OrderStatusEnum.PROCESSING_IN_WAREHOUSE.value, 'dest': OrderStatusEnum.SHIPPED.value},
            {'trigger': 'deliver', 'source': OrderStatusEnum.SHIPPED.value, 'dest': OrderStatusEnum.DELIVERED.value},
            
            # Cancellations
            {'trigger': 'cancel', 'source': OrderStatusEnum.PENDING_PAYMENT.value, 'dest': OrderStatusEnum.CANCELLED.value},
            {'trigger': 'cancel', 'source': OrderStatusEnum.PAID.value, 'dest': OrderStatusEnum.CANCELLED.value},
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
            {'trigger': 'pay', 'source': OrderStatusEnum.PENDING_PAYMENT.value, 'dest': OrderStatusEnum.PAID.value},
            {'trigger': 'process', 'source': OrderStatusEnum.PAID.value, 'dest': OrderStatusEnum.PROCESSING_IN_WAREHOUSE.value},
            {'trigger': 'ship', 'source': OrderStatusEnum.PROCESSING_IN_WAREHOUSE.value, 'dest': OrderStatusEnum.SHIPPED.value},
            {'trigger': 'deliver', 'source': OrderStatusEnum.SHIPPED.value, 'dest': OrderStatusEnum.DELIVERED.value},
            {'trigger': 'cancel', 'source': OrderStatusEnum.PENDING_PAYMENT.value, 'dest': OrderStatusEnum.CANCELLED.value},
            {'trigger': 'cancel', 'source': OrderStatusEnum.PAID.value, 'dest': OrderStatusEnum.CANCELLED.value},
        ]
        
        for trans in transitions:
            if trans['source'] == current_state:
                allowed.append(trans['dest'])
        return allowed

