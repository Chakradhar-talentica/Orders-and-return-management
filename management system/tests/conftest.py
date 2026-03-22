import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.database import Base
from app.core.config import settings
from app.models.models import Order, OrderStatus

# Create an in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db():
    """Create a fresh database for each test."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    yield db
    db.close()
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def sample_order(db):
    """Create a sample order for testing."""
    order = Order(
        order_number="ORD-TEST-001",
        customer_name="Test Customer",
        customer_email="test@example.com",
        customer_address="123 Test St, Test City",
        product_name="Test Product",
        product_price=100.00,
        quantity=2,
        total_amount=200.00,
        status=OrderStatus.PENDING_PAYMENT
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return order

