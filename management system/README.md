# ArtiCurated Order & Returns Management System

A robust, production-grade backend application for managing complex order and returns workflows with state machines, background job processing, and comprehensive API endpoints.

## Overview

ArtiCurated is a boutique online marketplace that sells high-value artisanal goods. This system manages the entire lifecycle of orders from payment to potential returns and refunds, with intricate state management and proper audit trails.

## Key Features

- **Complex Order State Management**: Enforce strict order lifecycle with a state machine (PENDING_PAYMENT → PAID → PROCESSING_IN_WAREHOUSE → SHIPPED → DELIVERED)
- **Multi-Step Returns Workflow**: Manage returns with approval workflows and state transitions (REQUESTED → APPROVED/REJECTED → IN_TRANSIT → RECEIVED → COMPLETED)
- **Asynchronous Background Jobs**: 
  - PDF invoice generation when orders are shipped
  - Refund processing through payment gateway when returns are completed
- **Comprehensive Audit Trail**: Full history tracking for all state changes
- **REST API**: Complete API endpoints for order and returns management
- **Database Integrity**: Proper state machine constraints and database relationships

## Tech Stack

- **Backend Framework**: FastAPI 0.100.0
- **ORM**: SQLAlchemy 2.0.20
- **Database**: SQLite (can be replaced with PostgreSQL)
- **Background Jobs**: Celery 5.3.1
- **Message Broker**: Redis 5.0.0
- **PDF Generation**: ReportLab 4.0.7
- **State Machine**: transitions 0.9.0
- **Testing**: pytest 7.4.3, pytest-cov 4.1.0

## Quick Start

### Prerequisites

- Python 3.9+
- Redis (for Celery broker)
- pip (Python package manager)

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd "management system"
```

2. **Create and activate virtual environment**
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env with your configuration
```

### Running the Application

#### 1. Start Redis (required for Celery)
```bash
# Using Docker (recommended)
docker run -d -p 6379:6379 redis:latest

# Or if Redis is installed locally
redis-server
```

#### 2. Start FastAPI Server
```bash
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: `http://localhost:8000`
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

#### 3. Start Celery Worker (in a separate terminal)
```bash
celery -A app.tasks worker --loglevel=info
```

#### 4. (Optional) Start Flower (Celery monitoring)
```bash
celery -A app.tasks flower --port=5555
```
Access Flower at: `http://localhost:5555`

### Running Tests

```bash
# Run all tests
pytest

# Run tests with coverage report
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/unit/test_order_state_machine.py

# Run with verbose output
pytest -v
```

Coverage report will be generated in `htmlcov/index.html`

## API Endpoints

### Orders API

#### Create Order
```bash
POST /api/orders
Content-Type: application/json

{
  "customer_name": "John Doe",
  "customer_email": "john@example.com",
  "customer_address": "123 Main St, City, State 12345",
  "product_name": "Handmade Ceramic Vase",
  "product_price": 150.00,
  "quantity": 2
}
```

#### Get Order
```bash
GET /api/orders/{order_id}
GET /api/orders/number/{order_number}
```

#### List Orders
```bash
GET /api/orders?skip=0&limit=10
```

#### Update Order Status
```bash
PUT /api/orders/{order_id}/pay         # PENDING_PAYMENT → PAID
PUT /api/orders/{order_id}/process     # PAID → PROCESSING_IN_WAREHOUSE
PUT /api/orders/{order_id}/ship        # PROCESSING_IN_WAREHOUSE → SHIPPED
PUT /api/orders/{order_id}/deliver     # SHIPPED → DELIVERED
PUT /api/orders/{order_id}/cancel      # Cancel from PENDING_PAYMENT or PAID
```

#### Get Order History
```bash
GET /api/orders/{order_id}/history
```

### Returns API

#### Create Return
```bash
POST /api/returns
Content-Type: application/json

{
  "order_id": 1,
  "reason": "Product damaged during shipping"
}
```

#### Get Return
```bash
GET /api/returns/{return_id}
GET /api/returns/number/{return_number}
GET /api/returns/order/{order_id}
```

#### List Returns
```bash
GET /api/returns?skip=0&limit=10
```

#### Update Return Status
```bash
PUT /api/returns/{return_id}/approve   # REQUESTED → APPROVED
PUT /api/returns/{return_id}/reject    # REQUESTED → REJECTED
PUT /api/returns/{return_id}/ship      # APPROVED → IN_TRANSIT
PUT /api/returns/{return_id}/receive   # IN_TRANSIT → RECEIVED
PUT /api/returns/{return_id}/complete  # RECEIVED → COMPLETED
```

#### Get Return History
```bash
GET /api/returns/{return_id}/history
```

## Project Structure

See [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) for detailed explanation of the project folder structure.

## Workflow Design

See [WORKFLOW_DESIGN.md](WORKFLOW_DESIGN.md) for:
- State machine diagrams
- Database schema
- Business rules and constraints

## API Specification

See [API-SPECIFICATION.md](API-SPECIFICATION.md) for complete API specification.

## Docker Deployment

```bash
# Start all services with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

Services started:
- PostgreSQL (port 5432)
- Redis (port 6379)
- FastAPI (port 8000)
- Celery Worker
- Flower (port 5555)

## Design Decisions

See [CHAT_HISTORY.md](CHAT_HISTORY.md) for a chronicle of design decisions and how AI was used to evaluate alternatives.

## Testing & Coverage

- Unit tests for state machines and business logic
- Integration tests for API endpoints
- Coverage target: 80%+ for critical paths
- Run tests with: `pytest --cov=app --cov-report=html`

## Common Issues & Troubleshooting

### Redis Connection Error
- Ensure Redis is running: `redis-cli ping` should return "PONG"
- Check Redis URL in configuration

### Database Locked
- SQLite has limited concurrency; use PostgreSQL for production
- Delete `test.db` if locked and restart

### Celery Tasks Not Running
- Ensure Celery worker is running in a separate terminal
- Check task name matches in imports
- Review Celery logs for errors

## Production Deployment

1. Use PostgreSQL instead of SQLite
2. Update environment variables for production
3. Enable SSL/TLS for API endpoints
4. Set up proper Redis with persistence
5. Use message queue monitoring (Flower)
6. Implement proper error handling and logging
7. Set up CI/CD pipeline

## License

[Your License Here]

## Support

For issues and questions, please create a GitHub issue.

