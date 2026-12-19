# Expense Tracker API

A modular expense tracker built with **Python, FastAPI, Pydantic and SQLite**.

This project demonstrates practical software engineering concepts, including layered architecture, REST API development, database persistence, input validation, structured logging, automated testing and reproducible dependency management.

## Features

- Create, retrieve, update and delete expenses.
- SQLite database persistence.
- Paginated expense listing.
- Request validation with Pydantic.
- Centralized API error handling.
- Structured JSON logging.
- Environment-based database configuration.
- Automated tests with pytest.
- Reproducible development environment using uv.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11+ | Programming language |
| FastAPI | REST API framework |
| Pydantic | Data validation and response models |
| SQLite | Database |
| Uvicorn | ASGI server |
| python-dotenv | Environment configuration |
| pytest | Automated testing |
| pytest-cov | Test coverage |
| httpx | API testing |

## Project Structure

```text
expense-tracker/
│
├── expense_tracker/
│   ├── __init__.py
│   ├── api.py
│   ├── api_routes.py
│   ├── api_schemas.py
│   ├── api_services.py
│   ├── config.py
│   ├── conftest.py
│   ├── exceptions.py
│   ├── logging_config.py
│   ├── storage.py
│   ├── test_api.py
│   ├── test_config.py
│   ├── test_main.py
│   ├── main.py
│   ├── expenses.py
│   └── reports.py
│
├── .env.example
├── .gitignore
├── pyproject.toml
├── uv.lock
└── README.md
```

## Architecture

The application follows a layered architecture that separates responsibilities.

| Layer | Module | Responsibility |
|---|---|---|
| API | `api.py`, `api_routes.py` | Application setup and HTTP endpoints |
| Schemas | `api_schemas.py` | Request validation and response models |
| Services | `api_services.py` | Business logic |
| Storage | `storage.py` | SQLite database operations |
| Configuration | `config.py` | Environment and database settings |
| Exceptions | `exceptions.py` | Application-specific exceptions |
| Logging | `logging_config.py` | Structured JSON logging |

This separation keeps business logic independent of HTTP concerns and makes the application easier to maintain and test.

## Installation

### 1. Clone the repository

```powershell
git clone https://github.com/lhmd11/expense-tracker.git
```

### 2. Navigate to the project directory

```powershell
cd expense-tracker
```

### 3. Install uv

If you do not already have uv installed, follow the official installation instructions:

https://docs.astral.sh/uv/getting-started/installation/

### 4. Synchronize the environment

```powershell
uv sync --locked
```

This creates the virtual environment and installs the exact dependency versions recorded in `uv.lock`, including development dependencies.

## Configuration

The application uses environment variables for configuration.

Create a local `.env` file:

```powershell
Copy-Item .env.example .env
```

The default configuration is:

```env
DATABASE_FILE=expenses.db
```

The database file is created in the project root.

You can override this setting using an operating-system environment variable.

Do not commit your `.env` file or database files to Git.

## Running the API

Start the development server:

```powershell
uv run uvicorn expense_tracker.api:app --reload --port 8001
```

The API will be available at:

- Base URL: http://127.0.0.1:8001
- Interactive Swagger documentation: http://127.0.0.1:8001/docs
- Health check: http://127.0.0.1:8001/health

You can change the port if necessary.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/expenses` | Create an expense |
| GET | `/expenses` | List expenses |
| GET | `/expenses/{expense_id}` | Retrieve an expense |
| PUT | `/expenses/{expense_id}` | Replace an expense |
| PATCH | `/expenses/{expense_id}` | Partially update an expense |
| DELETE | `/expenses/{expense_id}` | Delete an expense |
| GET | `/health` | Health check |

### Example: Create an expense

**Request**

```http
POST /expenses
Content-Type: application/json
```

```json
{
    "description": "Groceries",
    "category": "Food",
    "amount": 45.50
}
```

**Successful response — HTTP 201**

```json
{
    "id": 1,
    "description": "Groceries",
    "category": "Food",
    "amount": 45.5
}
```

### Example: List expenses

```http
GET /expenses?limit=10&offset=0
```

The response includes:

- `items`: expense records
- `total`: total number of matching records
- `limit`: requested page size
- `offset`: pagination offset
- `has_next`: whether another page exists

### Validation

The API enforces the following rules:

- Description and category cannot be empty.
- Leading and trailing whitespace is removed.
- Amount must be greater than zero.
- PATCH fields cannot be explicitly null or empty.

Missing expenses return HTTP 404.

## Running Tests

Run the complete test suite:

```powershell
uv run pytest -v
```

Run tests with coverage:

```powershell
uv run pytest --cov=expense_tracker --cov-report=term-missing -v
```

The test suite covers API endpoints, validation, configuration, error handling, database behavior and application functionality.

## Project Background

This project started as a simple Python expense tracker and evolved into a REST API backed by SQLite.

The application uses a layered architecture to separate API handling, business logic and database operations, with automated tests covering its core functionality.
