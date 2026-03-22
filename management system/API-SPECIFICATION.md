# API Specification

## Base URL
```
http://localhost:8000/api
```

## Authentication
Currently, the API has no authentication. In production, implement JWT or API keys.

## Response Format
All responses are JSON format. Error responses include a detail field.

## Status Codes
- `200`: Success
- `201`: Created
- `400`: Bad Request
- `404`: Not Found
- `500`: Internal Server Error

---

## Orders API

### 1. Create Order

**Endpoint**: `POST /orders`

**Request Body**:
```json
{
  "customer_name": "string",
  "customer_email": "string",
  "customer_address": "string",
  "product_name": "string",
  "product_price": number,
  "quantity": integer (default: 1)
}
```

**Response** (201):
```json
{
  "id": 1,
  "order_number": "ORD-20240319-ABC12345",
  "customer_name": "John Doe",
  "customer_email": "john@example.com",
  "customer_address": "123 Main St, City, State 12345",
  "product_name": "Handmade Ceramic Vase",
  "product_price": 150.00,
  "quantity": 2,
  "total_amount": 300.00,
  "status": "PENDING_PAYMENT",
  "created_at": "2024-03-19T10:30:00",
  "updated_at": "2024-03-19T10:30:00",
  "history": [
    {
      "id": 1,
      "old_status": null,
      "new_status": "PENDING_PAYMENT",
      "reason": "Order created",
      "changed_at": "2024-03-19T10:30:00"
    }
  ]
}
```

**Example cURL**:
```bash
curl -X POST http://localhost:8000/api/orders \
  -H "Content-Type: application/json" \
  -d '{
    "customer_name": "John Doe",
    "customer_email": "john@example.com",
    "customer_address": "123 Main St, City",
    "product_name": "Ceramic Vase",
    "product_price": 150.00,
    "quantity": 2
  }'
```

---

### 2. Get Order by ID

**Endpoint**: `GET /orders/{order_id}`

**Response** (200):
```json
{
  "id": 1,
  "order_number": "ORD-20240319-ABC12345",
  "customer_name": "John Doe",
  "customer_email": "john@example.com",
  "customer_address": "123 Main St, City, State 12345",
  "product_name": "Handmade Ceramic Vase",
  "product_price": 150.00,
  "quantity": 2,
  "total_amount": 300.00,
  "status": "PAID",
  "created_at": "2024-03-19T10:30:00",
  "updated_at": "2024-03-19T10:45:00",
  "history": []
}
```

**Example cURL**:
```bash
curl http://localhost:8000/api/orders/1
```

---

### 3. Get Order by Order Number

**Endpoint**: `GET /orders/number/{order_number}`

**Response**: Same as Get Order by ID

**Example cURL**:
```bash
curl http://localhost:8000/api/orders/number/ORD-20240319-ABC12345
```

---

### 4. List Orders

**Endpoint**: `GET /orders?skip=0&limit=10`

**Query Parameters**:
- `skip`: Number of records to skip (default: 0)
- `limit`: Number of records to return (default: 10, max: 100)

**Response** (200):
```json
[
  {
    "id": 1,
    "order_number": "ORD-20240319-ABC12345",
    ...
  },
  {
    "id": 2,
    "order_number": "ORD-20240319-DEF67890",
    ...
  }
]
```

**Example cURL**:
```bash
curl 'http://localhost:8000/api/orders?skip=0&limit=10'
```

---

### 5. Mark Order as Paid

**Endpoint**: `PUT /orders/{order_id}/pay`

**Response** (200):
```json
{
  "id": 1,
  "status": "PAID",
  "updated_at": "2024-03-19T10:45:00",
  ...
}
```

**Error** (400):
```json
{
  "detail": "Cannot transition from PAID to PAID. Allowed states: ['PROCESSING_IN_WAREHOUSE', 'CANCELLED']"
}
```

**Example cURL**:
```bash
curl -X PUT http://localhost:8000/api/orders/1/pay
```

---

### 6. Mark Order as Processing

**Endpoint**: `PUT /orders/{order_id}/process`

**Note**: Can only be called when order status is PAID

**Response** (200):
```json
{
  "id": 1,
  "status": "PROCESSING_IN_WAREHOUSE",
  ...
}
```

**Example cURL**:
```bash
curl -X PUT http://localhost:8000/api/orders/1/process
```

---

### 7. Mark Order as Shipped

**Endpoint**: `PUT /orders/{order_id}/ship`

**Note**: 
- Can only be called when order status is PROCESSING_IN_WAREHOUSE
- Automatically triggers invoice generation background task
- PDF is generated and saved to `invoices/` directory

**Response** (200):
```json
{
  "id": 1,
  "status": "SHIPPED",
  ...
}
```

**Triggered Task**:
- `generate_invoice_pdf` task queued to Celery

**Example cURL**:
```bash
curl -X PUT http://localhost:8000/api/orders/1/ship
```

---

### 8. Mark Order as Delivered

**Endpoint**: `PUT /orders/{order_id}/deliver`

**Note**: Can only be called when order status is SHIPPED

**Response** (200):
```json
{
  "id": 1,
  "status": "DELIVERED",
  ...
}
```

**Example cURL**:
```bash
curl -X PUT http://localhost:8000/api/orders/1/deliver
```

---

### 9. Cancel Order

**Endpoint**: `PUT /orders/{order_id}/cancel?reason=<optional_reason>`

**Query Parameters**:
- `reason`: Optional reason for cancellation (string)

**Note**: Can only be called when order status is PENDING_PAYMENT or PAID

**Response** (200):
```json
{
  "id": 1,
  "status": "CANCELLED",
  ...
}
```

**Error** (400):
```json
{
  "detail": "Order cannot be cancelled from PROCESSING_IN_WAREHOUSE status"
}
```

**Example cURL**:
```bash
curl -X PUT 'http://localhost:8000/api/orders/1/cancel?reason=Customer%20request'
```

---

### 10. Get Order History

**Endpoint**: `GET /orders/{order_id}/history`

**Response** (200):
```json
[
  {
    "id": 3,
    "old_status": "PROCESSING_IN_WAREHOUSE",
    "new_status": "SHIPPED",
    "reason": "Order shipped",
    "changed_at": "2024-03-19T11:30:00"
  },
  {
    "id": 2,
    "old_status": "PAID",
    "new_status": "PROCESSING_IN_WAREHOUSE",
    "reason": "Order being processed",
    "changed_at": "2024-03-19T11:00:00"
  },
  {
    "id": 1,
    "old_status": null,
    "new_status": "PENDING_PAYMENT",
    "reason": "Order created",
    "changed_at": "2024-03-19T10:30:00"
  }
]
```

**Example cURL**:
```bash
curl http://localhost:8000/api/orders/1/history
```

---

## Returns API

### 1. Create Return

**Endpoint**: `POST /returns`

**Request Body**:
```json
{
  "order_id": integer,
  "reason": "string"
}
```

**Note**: Order must be in DELIVERED status

**Response** (201):
```json
{
  "id": 1,
  "return_number": "RET-20240319-XYZ98765",
  "order_id": 1,
  "reason": "Product damaged during shipping",
  "status": "REQUESTED",
  "approved_by": null,
  "approval_reason": null,
  "refund_amount": 300.00,
  "refund_processed_at": null,
  "created_at": "2024-03-19T12:00:00",
  "updated_at": "2024-03-19T12:00:00",
  "history": [
    {
      "id": 1,
      "old_status": null,
      "new_status": "REQUESTED",
      "reason": "Return requested",
      "changed_at": "2024-03-19T12:00:00"
    }
  ]
}
```

**Error** (400):
```json
{
  "detail": "Return can only be initiated for DELIVERED orders. Current order status: SHIPPED"
}
```

**Example cURL**:
```bash
curl -X POST http://localhost:8000/api/returns \
  -H "Content-Type: application/json" \
  -d '{
    "order_id": 1,
    "reason": "Product damaged during shipping"
  }'
```

---

### 2. Get Return by ID

**Endpoint**: `GET /returns/{return_id}`

**Response** (200): Same as Create Return response

**Example cURL**:
```bash
curl http://localhost:8000/api/returns/1
```

---

### 3. Get Return by Return Number

**Endpoint**: `GET /returns/number/{return_number}`

**Response**: Same as Get Return by ID

**Example cURL**:
```bash
curl http://localhost:8000/api/returns/number/RET-20240319-XYZ98765
```

---

### 4. List Returns

**Endpoint**: `GET /returns?skip=0&limit=10`

**Query Parameters**:
- `skip`: Number of records to skip (default: 0)
- `limit`: Number of records to return (default: 10, max: 100)

**Response** (200):
```json
[
  {
    "id": 1,
    "return_number": "RET-20240319-XYZ98765",
    ...
  }
]
```

**Example cURL**:
```bash
curl 'http://localhost:8000/api/returns?skip=0&limit=10'
```

---

### 5. Get Returns by Order ID

**Endpoint**: `GET /returns/order/{order_id}`

**Response** (200):
```json
[
  {
    "id": 1,
    "return_number": "RET-20240319-XYZ98765",
    "order_id": 1,
    ...
  }
]
```

**Example cURL**:
```bash
curl http://localhost:8000/api/returns/order/1
```

---

### 6. Approve Return

**Endpoint**: `PUT /returns/{return_id}/approve`

**Request Body**:
```json
{
  "approved_by": "manager_name",
  "approval_reason": "Item condition acceptable"
}
```

**Note**: Can only be called when return status is REQUESTED

**Response** (200):
```json
{
  "id": 1,
  "status": "APPROVED",
  "approved_by": "manager_name",
  "approval_reason": "Item condition acceptable",
  ...
}
```

**Example cURL**:
```bash
curl -X PUT http://localhost:8000/api/returns/1/approve \
  -H "Content-Type: application/json" \
  -d '{
    "approved_by": "John Manager",
    "approval_reason": "Item condition acceptable"
  }'
```

---

### 7. Reject Return

**Endpoint**: `PUT /returns/{return_id}/reject`

**Request Body**:
```json
{
  "approved_by": "manager_name",
  "approval_reason": "Return window expired"
}
```

**Note**: Can only be called when return status is REQUESTED; is final

**Response** (200):
```json
{
  "id": 1,
  "status": "REJECTED",
  "approved_by": "manager_name",
  "approval_reason": "Return window expired",
  ...
}
```

**Example cURL**:
```bash
curl -X PUT http://localhost:8000/api/returns/1/reject \
  -H "Content-Type: application/json" \
  -d '{
    "approved_by": "John Manager",
    "approval_reason": "Return window expired"
  }'
```

---

### 8. Mark Return as In Transit

**Endpoint**: `PUT /returns/{return_id}/ship`

**Note**: Can only be called when return status is APPROVED

**Response** (200):
```json
{
  "id": 1,
  "status": "IN_TRANSIT",
  ...
}
```

**Example cURL**:
```bash
curl -X PUT http://localhost:8000/api/returns/1/ship
```

---

### 9. Mark Return as Received

**Endpoint**: `PUT /returns/{return_id}/receive`

**Note**: Can only be called when return status is IN_TRANSIT

**Response** (200):
```json
{
  "id": 1,
  "status": "RECEIVED",
  ...
}
```

**Example cURL**:
```bash
curl -X PUT http://localhost:8000/api/returns/1/receive
```

---

### 10. Complete Return (Process Refund)

**Endpoint**: `PUT /returns/{return_id}/complete`

**Note**: 
- Can only be called when return status is RECEIVED
- Automatically triggers refund processing background task
- Sets refund_processed_at timestamp

**Response** (200):
```json
{
  "id": 1,
  "status": "COMPLETED",
  "refund_processed_at": "2024-03-19T14:00:00",
  ...
}
```

**Triggered Task**:
- `process_refund` task queued to Celery

**Example cURL**:
```bash
curl -X PUT http://localhost:8000/api/returns/1/complete
```

---

### 11. Get Return History

**Endpoint**: `GET /returns/{return_id}/history`

**Response** (200):
```json
[
  {
    "id": 4,
    "old_status": "RECEIVED",
    "new_status": "COMPLETED",
    "reason": "Refund processed successfully",
    "changed_at": "2024-03-19T14:00:00"
  },
  {
    "id": 3,
    "old_status": "IN_TRANSIT",
    "new_status": "RECEIVED",
    "reason": "Return received at warehouse",
    "changed_at": "2024-03-19T13:30:00"
  },
  {
    "id": 2,
    "old_status": "APPROVED",
    "new_status": "IN_TRANSIT",
    "reason": "Return shipment in transit",
    "changed_at": "2024-03-19T13:00:00"
  },
  {
    "id": 1,
    "old_status": null,
    "new_status": "REQUESTED",
    "reason": "Return requested",
    "changed_at": "2024-03-19T12:00:00"
  }
]
```

**Example cURL**:
```bash
curl http://localhost:8000/api/returns/1/history
```

---

## Health Check

**Endpoint**: `GET /health`

**Response** (200):
```json
{
  "status": "healthy",
  "service": "order-management-system",
  "version": "1.0.0"
}
```

---

## Error Responses

### 404 Not Found
```json
{
  "detail": "Order not found"
}
```

### 400 Bad Request
```json
{
  "detail": "Cannot transition from PAID to PAID. Allowed states: ['PROCESSING_IN_WAREHOUSE', 'CANCELLED']"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

---

## Testing the API

### Quick Test Workflow

```bash
# 1. Create an order
ORDER=$(curl -s -X POST http://localhost:8000/api/orders \
  -H "Content-Type: application/json" \
  -d '{
    "customer_name": "Test Customer",
    "customer_email": "test@example.com",
    "customer_address": "123 Test St",
    "product_name": "Test Product",
    "product_price": 100.00,
    "quantity": 1
  }' | jq '.id')

# 2. Mark as paid
curl -X PUT http://localhost:8000/api/orders/$ORDER/pay

# 3. Mark as processing
curl -X PUT http://localhost:8000/api/orders/$ORDER/process

# 4. Mark as shipped (generates invoice)
curl -X PUT http://localhost:8000/api/orders/$ORDER/ship

# 5. Mark as delivered
curl -X PUT http://localhost:8000/api/orders/$ORDER/deliver

# 6. Create return
RETURN=$(curl -s -X POST http://localhost:8000/api/returns \
  -H "Content-Type: application/json" \
  -d "{
    \"order_id\": $ORDER,
    \"reason\": \"Not satisfied\"
  }" | jq '.id')

# 7. Approve return
curl -X PUT http://localhost:8000/api/returns/$RETURN/approve \
  -H "Content-Type: application/json" \
  -d '{"approved_by": "Manager", "approval_reason": "Approved"}'

# 8. Mark as shipped
curl -X PUT http://localhost:8000/api/returns/$RETURN/ship

# 9. Mark as received
curl -X PUT http://localhost:8000/api/returns/$RETURN/receive

# 10. Complete (process refund)
curl -X PUT http://localhost:8000/api/returns/$RETURN/complete
```

---

## API Documentation

Access interactive API documentation:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

