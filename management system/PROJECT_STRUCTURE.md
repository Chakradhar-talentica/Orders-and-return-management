# Project Structure

## Overview

The ArtiCurated Order & Returns Management System is organized following a clean architecture pattern with clear separation of concerns. Each module has a specific responsibility.

## Directory Structure

```
management system/
├── app/                          # Main application package
│   ├── core/                     # Core configuration and database setup
│   │   ├── __init__.py
│   │   ├── config.py             # Configuration management (settings, env vars)
│   │   ├── database.py           # Database engine and session setup
│   │   ├── order_state_machine.py    # Order workflow state machine
│   │   └── return_state_machine.py   # Return workflow state machine
│   │
│   ├── models/                   # SQLAlchemy ORM models
│   │   ├── __init__.py
│   │   └── models.py             # Order, Return, History models
│   │
│   ├── schemas/                  # Pydantic request/response schemas
│   │   ├── __init__.py
│   │   └── schemas.py            # Order and Return DTO schemas
│   │
│   ├── routes/                   # API endpoint handlers
│   │   ├── __init__.py           # Order endpoints
│   │   └── returns.py            # Return endpoints
│   │
│   ├── services/                 # Business logic layer
│   │   ├── order_service.py      # Order CRUD and state transitions
│   │   └── return_service.py     # Return CRUD and state transitions
│   │
│   └── tasks/                    # Celery background tasks
│       ├── __init__.py           # Celery app initialization
│       ├── invoice_tasks.py      # PDF invoice generation task
│       └── refund_tasks.py       # Refund processing task
│
├── tests/                        # Test suite
│   ├── __init__.py
│   ├── conftest.py               # pytest fixtures and configuration
│   ├── unit/                     # Unit tests
│   │   ├── __init__.py
│   │   ├── test_order_state_machine.py
│   │   └── test_return_state_machine.py
│   └── integration/              # Integration tests (for future)
│
├── migrations/                   # Alembic database migrations
│   ├── versions/                 # Migration scripts
│   └── env.py                    # Alembic configuration
│
├── main.py                       # FastAPI application entry point
├── requirements.txt              # Python dependencies
├── docker-compose.yml            # Docker Compose configuration
├── .env                          # Environment variables (not in git)
├── .gitignore                    # Git ignore rules
├── README.md                     # Project documentation
├── PROJECT_STRUCTURE.md          # This file
├── WORKFLOW_DESIGN.md            # Workflow and database design
├── API-SPECIFICATION.md          # API specification
└── CHAT_HISTORY.md               # Design decisions log
```

## Module Descriptions

### `app/core/`

**Purpose**: Core infrastructure and configuration

- **config.py**: Centralized configuration management using Pydantic Settings. Loads environment variables and provides app-wide settings (database URL, Redis URL, Celery config, etc.)

- **database.py**: SQLAlchemy setup with SQLite (can switch to PostgreSQL). Provides the database engine, session factory, and get_db() dependency for FastAPI.

- **order_state_machine.py**: Implements the Order state machine using the `transitions` library. Defines valid state transitions and provides helper methods to check and list allowed transitions.

- **return_state_machine.py**: Implements the Return state machine with similar structure and purpose for return workflow validation.

### `app/models/`

**Purpose**: Database models and enums

- **models.py**: SQLAlchemy ORM models:
  - `Order`: Represents a customer order with status, customer info, and product details
  - `OrderHistory`: Audit trail for order state changes
  - `Return`: Represents a return request linked to an order
  - `ReturnHistory`: Audit trail for return state changes
  - Enums: `OrderStatus` and `ReturnStatus` defining all valid states

### `app/schemas/`

**Purpose**: Request/Response validation

- **schemas.py**: Pydantic models for API contract:
  - `OrderCreate`, `OrderResponse`: Order creation and API responses
  - `ReturnCreate`, `ReturnResponse`: Return creation and API responses
  - `OrderHistoryResponse`, `ReturnHistoryResponse`: History audit trails
  - Status enums matching the database models

### `app/routes/`

**Purpose**: HTTP API endpoints

- **__init__.py** (orders router): Handles all order-related endpoints:
  - Create order
  - Get orders (by ID or number)
  - List orders with pagination
  - Update order status (pay, process, ship, deliver, cancel)
  - Get order history

- **returns.py**: Handles all return-related endpoints:
  - Create return
  - Get returns
  - List returns
  - Update return status (approve, reject, ship, receive, complete)
  - Get return history
  - Triggers background tasks for refund processing

### `app/services/`

**Purpose**: Business logic layer

- **order_service.py**: Order business logic:
  - Create orders with validation
  - Retrieve orders
  - Update order status with state machine validation
  - Add audit history entries
  - Cancel orders with proper constraints

- **return_service.py**: Return business logic:
  - Create returns (only for DELIVERED orders)
  - Approve/reject returns
  - Track return shipment (IN_TRANSIT → RECEIVED)
  - Mark return completed
  - Add audit history entries
  - Validate state transitions

### `app/tasks/`

**Purpose**: Asynchronous background job processing

- **__init__.py**: Celery application setup with broker (Redis) and result backend configuration.

- **invoice_tasks.py**: PDF invoice generation task:
  - Triggered when order moves to SHIPPED status
  - Uses ReportLab to generate professional PDF invoices
  - Simulates email sending to customer
  - Saves invoice to file system

- **refund_tasks.py**: Refund processing task:
  - Triggered when return status becomes COMPLETED
  - Simulates payment gateway API call
  - Processes customer refund
  - Sends confirmation email to customer

### `tests/`

**Purpose**: Automated testing

- **conftest.py**: pytest configuration and shared fixtures:
  - Test database setup/teardown
  - Sample order fixture for tests

- **unit/test_order_state_machine.py**: Unit tests for order state transitions
- **unit/test_return_state_machine.py**: Unit tests for return state transitions

## Data Flow

### Order Creation Flow

1. Client sends POST request to `/api/orders`
2. FastAPI validates request with `OrderCreate` schema
3. Route handler calls `OrderService.create_order()`
4. Service creates Order record and initial history entry
5. Response returned with `OrderResponse` schema

### Order Status Update Flow

1. Client sends PUT request to `/api/orders/{id}/pay` (or other status)
2. Route handler calls `OrderService.update_order_status()`
3. Service validates transition using `OrderStateMachine`
4. If valid, updates order and adds history entry
5. If status is SHIPPED, triggers `generate_invoice_pdf` Celery task
6. Response returned

### Return Creation & Processing Flow

1. Client sends POST to `/api/returns` for DELIVERED order
2. `ReturnService.create_return()` validates order is DELIVERED
3. Return created in REQUESTED status
4. Manager approves/rejects via `/api/returns/{id}/approve` or `/reject`
5. Return moves through IN_TRANSIT → RECEIVED
6. When `/complete` is called, `process_refund` task is triggered
7. Celery worker processes refund asynchronously

## Key Design Patterns

### Service Layer Pattern
- All database operations go through services (OrderService, ReturnService)
- Services handle business logic and validation
- Routes just handle HTTP concerns

### State Machine Pattern
- `transitions` library ensures valid state transitions
- State machines prevent invalid state changes at the code level
- Provides clear audit trail

### Async Task Pattern
- Celery processes long-running tasks asynchronously
- Redis broker ensures task reliability
- Tasks can be monitored via Flower

### Dependency Injection
- FastAPI's `Depends()` injects database session
- Clean testability with mock dependencies

## Database Relationships

```
Order (1) ──→ (N) OrderHistory
  ↓
  └──→ (N) Return (1) ──→ (N) ReturnHistory
```

- One Order can have multiple state history entries
- One Order can have multiple Returns (customer can try returns multiple times)
- Each Return can have multiple state history entries

## Technology Choices

| Component | Choice | Reason |
|-----------|--------|--------|
| Framework | FastAPI | Async-first, automatic docs, type-safe |
| ORM | SQLAlchemy | Flexible, supports multiple databases |
| DB | SQLite (dev) | Zero setup, file-based; use PostgreSQL for prod |
| State Machines | transitions | Simple, well-tested, clear API |
| Async Jobs | Celery | Industry standard, reliable, with monitoring |
| Message Broker | Redis | Fast, in-memory, perfect for small-medium workloads |
| PDF Generation | ReportLab | Pure Python, no external dependencies |
| Testing | pytest | Powerful, excellent plugins, community support |

## Future Enhancements

- PostgreSQL for production deployments
- JWT authentication for API
- Role-based access control (RBAC)
- WebSocket support for real-time updates
- Event streaming with Kafka
- Advanced search/filtering with Elasticsearch
- Rate limiting and API quotas
- Payment gateway integration (Stripe, PayPal)
- Email service integration (SendGrid, AWS SES)
- Prometheus metrics and monitoring

