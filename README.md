Payments Decision Service

A tiny, production-minded slice of a payments flow where a user initiates a payment and an agentic AI assists with checks and recommendations.


How to Run Locally?

Backend Setup:
```bash
# 1. Install backend dependencies
pip install -r requirements.txt

# 2. (Optional) Seed demo data
python -m app.db.seed

# 3. Start the FastAPI server
uvicorn app.main:app --reload
```

Frontend Setup:
```bash
# 1. Navigate to frontend directory
cd frontend

# 2. Install frontend dependencies
npm install

# 3. Create .env file with API key
echo "REACT_APP_API_KEY=testkey" > .env

# 4. Start the React development server
npm start
```

The frontend will be available at http://localhost:3000 and will connect to the backend at http://localhost:8000.



Architecture Diagram (ASCII)

Frontend (React + TypeScript)
+------------------------+
|     PaymentForm        |      +-----------------+
|     (User Input)       |      |                 |
+------------------------+      |    API Layer    |
           |                   |  (Fetch, Auth)  |
           v                   |                 |
+------------------------+    |                 |
|    DecisionCard +      |<-->|                 |
|    AgentTrace         |     +-----------------+
+------------------------+            |
                                    v
+-------------------+      +-------------------+      +-------------------+
|  React Frontend   | ---> | FastAPI Backend   | ---> |   SQLite DB       |
+-------------------+      +-------------------+      +-------------------+
                                  |                          |
                                  v                          |
                          Agent Orchestrator                 |
                                  |                          |
                                  v                          |
                          Tools & Services                   |
                          ----------------                   |
                          - getBalance                       |
                          - getRiskSignals                   |
                          - createCase                       |
                                  |                          |
                                  v                          |
                          Core Features                      |
                          -------------                      |
                          - Decision Logic                   |
                          - Rate Limiting                    |
                          - Idempotency                      |
                          - Metrics                          |
                                  |                          |
                                  v                          |
                          Observability                      |
                          -------------                      |
                          - Logging                          |
                          - Trace IDs                        |
                          - Metrics Dashboard                |


What I Optimized?

Latency:
- Used async tool calls and agent orchestration.
- Pre-validation and retry logic for agent tools.
- Metrics endpoint tracks p95 latency.

Simplicity:
- Deterministic stubs for tools.
- In-memory rate limiter and metrics for easy setup.
- Minimal dependencies.

Security:
- API key required for all endpoints.
- PII (customerId) redacted in logs.
- Input validation via Pydantic models.


Frontend Architecture

Technologies:
- React with TypeScript for type safety
- Modern React Hooks for state management
- Responsive UI with Tailwind CSS
- Environment variables for configuration

Components:
- PaymentForm: Handles payment input with validation
- DecisionCard: Displays decision results
- AgentTrace: Shows agent decision process

Features:
- Real-time latency tracking
- Error handling and loading states
- Responsive design
- API key authentication

Trade-offs:
- In-memory rate limiter vs Redis:
- Chose in-memory for simplicity and local development.
- Would use Redis for distributed rate limiting in production.

SQLite vs Postgres/MySQL:
- Used SQLite for easy local setup.
- Can be swapped for a more robust DB if needed.

No external LLM/AI:
- Agent is a deterministic orchestrator, not a true AI.

Frontend State Management:
- Using React's built-in useState for simplicity.
- Could use Redux/MobX for more complex state needs.


Sample cURL for POST /payments/decide

curl --location 'http://localhost:8000/payments/decide' \
--header 'Content-Type: application/json' \
--header 'X-API-Key: testkey' \
--data '{
  "customerId": "c_123",
  "amount": 125.50,
  "currency": "USD",
  "payeeId": "p_789",
  "idempotencyKey": "uuid-1"
}'



System Features

Performance Monitoring:
- Real-time p95 latency tracking
- Request count and decision metrics
- Agent operation timing
- Tool execution statistics

Security Measures:
- API key authentication (X-API-Key header)
- PII data redaction in logs
- Input validation with Pydantic
- Rate limiting per customer
- Idempotency key validation

Observability Tools:
- Structured logging with correlation IDs
- Metrics dashboard endpoint
- Request tracing
- Agent decision tracking
- Error monitoring

Agent Capabilities:
- Tool Orchestration:
  - getBalance: Check customer funds
  - getRiskSignals: Evaluate transaction risk
  - createCase: Generate investigation cases
  
- Decision Logic:
  - Allow: Safe transactions within limits
  - Review: Suspicious or high-value payments
  - Block: High-risk or invalid transactions
  
- Error Handling:
  - Automatic retries (up to 2 attempts)
  - Graceful degradation
  - Comprehensive error messages

Testing Scenarios:
- Allow Case:
  ```json
  {
    "customerId": "c_123",
    "amount": 50.00,
    "currency": "USD",
    "payeeId": "p_789",
    "idempotencyKey": "uuid-allow"
  }
  ```

- Review Case:
  ```json
  {
    "customerId": "c_123",
    "amount": 400.00,
    "currency": "USD",
    "payeeId": "p_789",
    "idempotencyKey": "uuid-review"
  }
  ```

- Block Case:
  ```json
  {
    "customerId": "c_high_risk",
    "amount": 5000.00,
    "currency": "USD",
    "payeeId": "p_789",
    "idempotencyKey": "uuid-block"
  }
  ```
