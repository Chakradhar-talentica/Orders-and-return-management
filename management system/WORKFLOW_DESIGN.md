# Workflow Design

## State Machine Diagrams

### Order State Machine

```
                          ┌─────────────────┐
                          │  PENDING_PAYMENT│
                          └────────┬─────────┘
                                   │
                    ┌──────────────pay──────────────┐
                    │                               │
                    v                               │
              ┌──────────┐                    ┌──────────┐
              │   PAID   │                    │CANCELLED │ (can cancel from here)
              └────┬─────┘                    └──────────┘
                   │
              process
                   │
                   v
      ┌─────────────────────────────────┐
      │PROCESSING_IN_WAREHOUSE         │
      └────────┬──────────────────────┘
               │
            ship
               │
               v
          ┌──────────┐
          │ SHIPPED  │
          └────┬─────┘
               │
           deliver
               │
               v
          ┌───────────┐
          │ DELIVERED │
          └───────────┘
```

**Valid State Transitions**:
- PENDING_PAYMENT → PAID
- PENDING_PAYMENT → CANCELLED
- PAID → PROCESSING_IN_WAREHOUSE
- PAID → CANCELLED
- PROCESSING_IN_WAREHOUSE → SHIPPED
- SHIPPED → DELIVERED

**Business Rules**:
1. Orders start in PENDING_PAYMENT
2. Payment must be received before processing
3. Can only cancel from PENDING_PAYMENT or PAID states
4. No order can skip states
5. Returns can only be initiated for DELIVERED orders
6. Invoice is automatically generated when order is SHIPPED

### Return State Machine

```
                    ┌──────────────┐
                    │  REQUESTED   │
                    └────────┬─────────────┐
                             │             │
                        approve       reject
                             │             │
                             v             v
                      ┌────────────┐  ┌────────┐
                      │  APPROVED  │  │REJECTED│ (final state)
                      └────┬───────┘  └────────┘
                           │
                      ship_return
                           │
                           v
                     ┌────────────┐
                     │  IN_TRANSIT│
                     └────┬───────┘
                          │
                    receive_return
                          │
                          v
                     ┌─────────┐
                     │RECEIVED │
                     └────┬────┘
                          │
                   process_refund
                          │
                          v
                    ┌───────────┐
                    │ COMPLETED │ (final state, refund processed)
                    └───────────┘
```

**Valid State Transitions**:
- REQUESTED → APPROVED
- REQUESTED → REJECTED
- APPROVED → IN_TRANSIT
- IN_TRANSIT → RECEIVED
- RECEIVED → COMPLETED

**Business Rules**:
1. Returns can only be initiated for DELIVERED orders
2. Manager must approve/reject before customer ships back
3. Cannot approve a return if already rejected
4. Refund is processed automatically when return is COMPLETED
5. Full audit trail maintained for compliance

## Database Schema

### Orders Table

```sql
CREATE TABLE orders (
    id              INTEGER PRIMARY KEY,
    order_number    VARCHAR(50) UNIQUE NOT NULL,
    customer_name   VARCHAR(255) NOT NULL,
    customer_email  VARCHAR(255) NOT NULL,
    customer_address VARCHAR(500) NOT NULL,
    product_name    VARCHAR(255) NOT NULL,
    product_price   FLOAT NOT NULL,
    quantity        INTEGER DEFAULT 1,
    total_amount    FLOAT NOT NULL,
    status          ENUM('PENDING_PAYMENT', 'PAID', 'PROCESSING_IN_WAREHOUSE', 'SHIPPED', 'DELIVERED', 'CANCELLED'),
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
```

**Indexes**:
- `order_number` (unique)
- `id` (primary key)

### Order History Table

```sql
CREATE TABLE order_history (
    id              INTEGER PRIMARY KEY,
    order_id        INTEGER NOT NULL FOREIGN KEY,
    old_status      ENUM(...) NULLABLE,
    new_status      ENUM(...) NOT NULL,
    reason          TEXT NULLABLE,
    changed_at      DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

**Purpose**: Complete audit trail of all order state changes
**Indexed by**: `order_id` for fast history lookup

### Returns Table

```sql
CREATE TABLE returns (
    id              INTEGER PRIMARY KEY,
    return_number   VARCHAR(50) UNIQUE NOT NULL,
    order_id        INTEGER NOT NULL FOREIGN KEY,
    reason          TEXT NOT NULL,
    status          ENUM('REQUESTED', 'APPROVED', 'REJECTED', 'IN_TRANSIT', 'RECEIVED', 'COMPLETED'),
    approved_by     VARCHAR(255) NULLABLE,
    approval_reason TEXT NULLABLE,
    refund_amount   FLOAT NOT NULL,
    refund_processed_at DATETIME NULLABLE,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
```

**Constraints**:
- `order_id` must reference a valid order
- `status` follows state machine rules
- One order can have multiple returns

### Return History Table

```sql
CREATE TABLE return_history (
    id              INTEGER PRIMARY KEY,
    return_id       INTEGER NOT NULL FOREIGN KEY,
    old_status      ENUM(...) NULLABLE,
    new_status      ENUM(...) NOT NULL,
    reason          TEXT NULLABLE,
    changed_at      DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

**Purpose**: Complete audit trail of all return state changes

## Entity Relationship Diagram

```
┌─────────────────────────────────────────┐
│              Order                      │
├─────────────────────────────────────────┤
│ id (PK)                                 │
│ order_number (UNIQUE)                   │
│ customer_name                           │
│ customer_email                          │
│ customer_address                        │
│ product_name                            │
│ product_price                           │
│ quantity                                │
│ total_amount                            │
│ status (FK state machine)               │
│ created_at                              │
│ updated_at                              │
└────────────┬───────────────────────────┘
             │
             │ (1:N)
             │
    ┌────────▼──────────────────────────────┐
    │         OrderHistory                  │
    ├───────────────────────────────────────┤
    │ id (PK)                               │
    │ order_id (FK)                         │
    │ old_status                            │
    │ new_status                            │
    │ reason                                │
    │ changed_at                            │
    └───────────────────────────────────────┘

┌─────────────────────────────────────────┐
│              Order                      │
└────────────┬───────────────────────────┘
             │
             │ (1:N)
             │
    ┌────────▼──────────────────────────────┐
    │           Return                      │
    ├───────────────────────────────────────┤
    │ id (PK)                               │
    │ return_number (UNIQUE)                │
    │ order_id (FK)                         │
    │ reason                                │
    │ status (FK state machine)             │
    │ approved_by                           │
    │ approval_reason                       │
    │ refund_amount                         │
    │ refund_processed_at                   │
    │ created_at                            │
    │ updated_at                            │
    └────────┬──────────────────────────────┘
             │
             │ (1:N)
             │
    ┌────────▼──────────────────────────────┐
    │      ReturnHistory                    │
    ├───────────────────────────────────────┤
    │ id (PK)                               │
    │ return_id (FK)                        │
    │ old_status                            │
    │ new_status                            │
    │ reason                                │
    │ changed_at                            │
    └───────────────────────────────────────┘
```

## Business Rules & Constraints

### Order Rules

1. **Creation Rule**: Every order starts in PENDING_PAYMENT
2. **Payment Rule**: Order cannot progress until payment is received (PAID state)
3. **Processing Rule**: Warehouse must mark order as processing before shipping
4. **Shipping Rule**: Invoice must be generated when order enters SHIPPED state
5. **Cancellation Rule**: Orders can only be cancelled from PENDING_PAYMENT or PAID states
6. **Return Eligibility**: Returns can only be initiated for DELIVERED orders

### Return Rules

1. **Initiation Rule**: Return can only be requested for DELIVERED orders
2. **Approval Rule**: Customer cannot receive refund until manager approves
3. **Rejection Rule**: Rejected returns are final (no further transitions)
4. **Completion Rule**: Return can only be completed after warehouse receives item
5. **Refund Rule**: Refund is automatically processed when return is COMPLETED
6. **History Rule**: All state changes must be logged for audit purposes

## Asynchronous Task Flows

### Invoice Generation Flow

```
Order Status Update (→ SHIPPED)
    ↓
trigger generate_invoice_pdf task
    ↓
Celery Worker:
    - Create PDF with order details
    - Save invoice to file system
    - Send email to customer
    - Log completion
    ↓
Email notification to customer
```

### Refund Processing Flow

```
Return Status Update (→ COMPLETED)
    ↓
trigger process_refund task
    ↓
Celery Worker:
    - Call payment gateway API
    - Process refund
    - Send refund confirmation email
    - Log transaction
    ↓
Refund sent to customer's original payment method
```

## Data Consistency

### Transaction Safety
- All state changes are transactional
- History entries are created atomically with state changes
- Foreign key constraints prevent orphaned records

### Audit Trail
- Every state change is logged with:
  - Previous state
  - New state
  - Timestamp
  - Reason for change
  - User who made change (if applicable)

### Idempotency
- Celery tasks are idempotent where possible
- Duplicate status updates return existing state
- No double-charging or double-refunding

## Scale Considerations

### Current Design (Small-Medium)
- SQLite sufficient for development
- Redis single instance for task queue
- Celery for background processing

### Production Scaling
- PostgreSQL for multi-user concurrency
- Redis Cluster for high availability
- Celery with dedicated worker nodes
- Message queue monitoring with Flower
- Rate limiting on API endpoints
- Caching layer (Redis) for frequently accessed data

## Compliance & Audit

- Complete state history maintained
- Timestamp on every change
- User attribution where applicable
- Cannot delete history (immutable log)
- Exportable audit reports possible
- GDPR compliant data structure

