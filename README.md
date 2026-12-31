# QuickCart - Real-Time E-Commerce & Order Processing Platform

QuickCart is a containerized e-commerce backend built with **FastAPI,
PostgreSQL, Docker, Python, and AWS SQS**. It demonstrates asynchronous
order processing using a message queue and an independent background
worker.

The project focuses on backend development, containerization, AWS
integration, database management, and reliable event processing.

## Architecture

QuickCart uses an event-driven architecture to process e-commerce orders
asynchronously. The FastAPI backend handles client requests, PostgreSQL
stores product and order data, and Amazon SQS delivers order events to
an independent Python background worker.


![QuickCart Architecture](docs/architecture.png)

**Supporting AWS components:**

-   **Amazon SQS:** Delivers order events asynchronously.
-   **Amazon SQS Dead Letter Queue (DLQ):** Holds messages that
    repeatedly fail processing according to the queue redrive policy.
-   **Amazon ECR:** Stores Docker container images.
-   **AWS IAM:** Defines permissions for AWS-integrated application
    components.
-   **Amazon CloudWatch:** A log group is prepared for a future ECS
    deployment.

## Key Features

### 1. REST API

-   Built with FastAPI.
-   Product listing and product lookup.
-   Order creation and order retrieval.
-   Request validation using Pydantic.
-   Health-check endpoint.
-   Interactive API documentation through Swagger UI.

### 2. Database Management

-   PostgreSQL relational database.
-   SQLAlchemy ORM.
-   Product inventory management.
-   Order persistence.
-   Database transactions and row-level locking.

### 3. Asynchronous Order Processing

-   Order events are published to Amazon SQS.
-   An independent Python worker consumes messages.
-   Order status transitions from `PLACED` to `PROCESSING` to
    `COMPLETED`.
-   Messages are deleted from SQS only after successful processing.

### 4. Reliability and Error Handling

-   SQS visibility timeout and retry configuration.
-   Dead Letter Queue for repeatedly failing messages.
-   Exponential backoff for AWS polling errors.
-   Invalid messages are logged and remain subject to the queue retry
    policy.
-   Database-backed idempotency using a unique event key.
-   Duplicate events are skipped to prevent repeated processing.

### 5. Containerization

-   Dockerfile based on Python 3.13 slim.
-   Docker Compose orchestration.
-   Separate API, database, and worker containers.
-   Persistent PostgreSQL Docker volume.
-   Database health checks and service dependencies.

## Technology Stack

  Category             Technologies
  -------------------- ---------------------------
  Backend              Python, FastAPI
  Database             PostgreSQL
  ORM                  SQLAlchemy
  Cloud                Amazon Web Services (AWS)
  Messaging            Amazon SQS
  Containerization     Docker, Docker Compose
  AWS SDK              Boto3
  API Documentation    Swagger UI
  Container Registry   Amazon ECR
  Version Control      Git, GitHub
  CI/CD                Jenkins
  Monitoring           Prometheus, Grafana

## Getting Started

### Prerequisites

-   Python 3.13
-   Docker Desktop
-   AWS CLI
-   AWS account with permission to access the configured SQS queue
-   Git

### 1. Clone the repository

Replace the placeholder with the actual repository URL:

``` bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd QuickCart
```

### 2. Configure environment variables

Create a `.env` file in the project root:

``` ini
DATABASE_URL=postgresql+psycopg2://quickcart:quickcart123@db:5432/quickcart
AWS_REGION=ap-south-1
SQS_QUEUE_URL=<YOUR_SQS_QUEUE_URL>
```

Configure AWS authentication using an appropriate AWS credential
provider. For local development, ensure the credentials are available to
the API and worker containers. If using temporary credentials, refresh
them after they expire and recreate the relevant containers so they
receive the refreshed environment.

**Security:** Never commit AWS access keys, secret keys, session tokens,
or `.env` files to GitHub. Use IAM roles for deployed workloads wherever
possible.

### 3. Start the application

``` bash
docker compose up -d --build
```

Check the container status:

``` bash
docker compose ps
```

### 4. Access the API

  Resource       URL
  -------------- ------------------------------
  API            http://localhost:8000
  Swagger UI     http://localhost:8000/docs
  Health Check   http://localhost:8000/health
  Prometheus     http://localhost:9090
  Grafana        http://localhost:3000

### 5. View application logs

API logs:

``` bash
docker compose logs -f api
```

Worker logs:

``` bash
docker compose logs -f worker
```

### 6. Stop the application

``` bash
docker compose stop
```

The PostgreSQL data volume is persistent. Avoid removing the volume when
stopping or restarting the application if you want to retain the
database contents.

## API Endpoints

  Method   Endpoint                   Description
  -------- -------------------------- --------------------------
  GET      `/`                        Welcome endpoint
  GET      `/health`                  Application health check
  GET      `/products/`               Retrieve all products
  GET      `/products/{product_id}`   Retrieve a product
  POST     `/orders/create`           Create an order
  GET      `/orders/`                 Retrieve orders
  GET      `/metrics/`                Application metrics

### Example: Create an Order

**Endpoint:** `POST /orders/create`

Example request body:

``` json
{
  "customer_id": 1,
  "items": [
    {
      "product_id": 3,
      "quantity": 1
    }
  ]
}
```

The API validates product availability, updates inventory, saves the
order, and attempts to publish an `ORDER_PLACED` event to Amazon SQS.

## Order Processing Workflow

1.  The client submits an order through the FastAPI endpoint.
2.  The API validates the requested products and quantities.
3.  PostgreSQL stores the order and updates product stock.
4.  The API publishes an order event to Amazon SQS.
5.  The background worker receives the event.
6.  The worker validates the event and checks its idempotency key.
7.  The worker updates the order status in PostgreSQL.
8.  The SQS message is deleted after successful processing.
9.  Repeatedly failing messages can be moved to the DLQ according to the
    queue redrive policy.

## Reliability Implementation

### Idempotency

The worker uses a separate `processed_events` database table.

A unique event key is generated using the event type and order ID:

``` text
ORDER_PLACED:<order_id>
```

PostgreSQL's unique constraint prevents duplicate event records.
Duplicate deliveries are detected and skipped.

### Retry and Dead Letter Queue

The SQS main queue is configured with a visibility timeout and a maximum
receive count. Messages that repeatedly fail processing can be routed to
the configured DLQ according to the redrive policy.

The worker also implements exponential backoff when AWS polling fails.

## AWS Infrastructure

The following AWS components were configured or prepared during the
project:

-   Amazon ECR repository for the QuickCart Docker image.
-   Amazon SQS main queue and Dead Letter Queue.
-   Amazon ECS cluster.
-   ECS task execution role.
-   Separate API and worker IAM task roles.
-   CloudWatch log group.
-   VPC and security group configuration.
-   RDS DB subnet group preparation.
-   Lambda handler package.

**Deployment status:** TThe application has been tested using local Docker Compose with AWS SQS integration. Jenkins CI and application monitoring have been configured. The Lambda handler was packaged and tested locally with mocked events. The ECS cluster and related IAM/logging resources were prepared, but the application has not been deployed to ECS and the database has not been deployed to RDS.

## Testing and Validation

The following scenarios have been tested:

-   API health-check verification.
-   Product retrieval and inventory updates.
-   Order creation and PostgreSQL persistence.
-   SQS event publishing and consumption.
-   Background worker order processing.
-   Successful order status updates.
-   Duplicate event detection and idempotency.
-   Invalid message handling.
-   SQS retry and DLQ configuration.
-   Docker container startup and health verification.
-   Jenkins pipeline and automated API tests.
-   Prometheus metrics endpoint and target verification.
-   Grafana dashboard configuration.
-   API request-rate and response-time monitoring.
-   Lambda handler testing with mocked events.

## Current Limitations

-   Order completion is simulated.
-   Cart data is currently maintained in memory.
-   The API commits the database transaction before publishing to SQS. 
-   Local Docker authentication uses temporary AWS credentials that need
    refreshing when expired.


