# Analytics and Metrics Service

A lightweight analytics service for collecting usage metrics and generating reports with **exactly 350 lines of Python code** across all files.

## Architecture

- **FastAPI** HTTP API for metric collection
- **SQLite** for metrics storage
- **Pydantic** models for data validation
- **Async/await** for non-blocking operations

## Core Components

### 1. Models (`models.py` - 70 lines)
- `MetricType`: Enum for supported metric types
- `MetricRequest`: API request model
- `Metric`: Core metric storage model
- `UserStats`: User statistics aggregation
- `DailyReport`: Daily system report
- `SystemMetrics`: System-wide metrics
- `HealthStatus`: Service health model

### 2. Collector (`collector.py` - 80 lines)
- `MetricCollector`: Handles database operations
- `init_db()`: Initialize SQLite schema
- `record_metric()`: Store individual metrics
- `get_user_stats()`: Aggregate user statistics
- `get_system_metrics()`: System-wide aggregations

### 3. Reports (`reports.py` - 40 lines)
- `ReportGenerator`: Generate analytics reports
- `generate_daily_report()`: Daily system summary

### 4. Main API (`main.py` - 160 lines)
- FastAPI application with 9 endpoints
- Background task processing
- Error handling and validation
- Health checks

## API Endpoints

### Core Functions
```python
# Record a metric
POST /metrics
{
  "type": "api_call",
  "value": 1.0,
  "user_id": "user123",
  "metadata": {"endpoint": "/chat"}
}

# Get user statistics
GET /metrics/users/{user_id}/stats?days=7

# Generate daily report
GET /reports/daily?date=2024-01-15
```

### Additional Endpoints
- `GET /health` - Service health check
- `GET /metrics/system` - System-wide metrics
- `POST /metrics/batch` - Batch metric recording
- `GET /metrics/types` - Available metric types
- `DELETE /metrics/users/{user_id}` - Delete user data

## Metric Types

1. **api_call** - Track API usage
2. **tool_execution** - MCP tool usage
3. **cost** - Track spending
4. **session** - User sessions

## Database Schema

```sql
CREATE TABLE metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    type TEXT NOT NULL,
    value REAL NOT NULL,
    user_id TEXT NOT NULL,
    metadata TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

## Usage Examples

### Record API Call
```python
import httpx

# Record an API call
response = await httpx.post("http://localhost:8000/metrics", json={
    "type": "api_call",
    "value": 1.0,
    "user_id": "user123",
    "metadata": {"endpoint": "/chat", "duration_ms": 245}
})
```

### Get User Stats
```python
# Get 7-day user statistics
stats = await httpx.get("http://localhost:8000/metrics/users/user123/stats?days=7")
```

### Generate Reports
```python
# Daily system report
report = await httpx.get("http://localhost:8000/reports/daily")
```

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the service
python main.py

# Service runs on http://localhost:8000
# API docs at http://localhost:8000/docs
```

## Features

- **Lightweight**: Only 350 lines total
- **Async**: Non-blocking operations
- **Validated**: Pydantic models
- **Indexed**: Optimized database queries
- **Batched**: Bulk metric recording
- **Aggregated**: User and system statistics
- **Reported**: Daily system summaries
- **Healthy**: Built-in health checks

## Performance

- Background task processing for metric storage
- Database indexes for fast queries
- Batch operations for bulk data
- Async operations throughout
- In-memory caching via SQLite

This service provides essential analytics capabilities while maintaining simplicity and performance within the strict line limit constraint.