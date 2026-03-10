# TDD Practice Project

A simple FastAPI project built using Test-Driven Development (TDD) principles.

## Features
- **Account Management**: Create, read, update, and delete accounts.
- **Product Management**: Create, read, update, and delete products.
- **Database**: PostgreSQL with SQLAlchemy (Async).


## Setup

1. **Install Dependencies**:
   ```bash
   uv sync
   ```

2. **Run Migrations**:
   ```bash
   uv run alembic upgrade head
   ```

## Running the App

Start the server:
```bash
uv run uvicorn app.main:app --reload
```
API docs: `http://localhost:8000/docs`

## Running Tests

Run all tests:
```bash
uv run pytest
```
