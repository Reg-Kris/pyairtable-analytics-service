"""FastAPI analytics service for collecting and reporting metrics."""
import time
from datetime import datetime
from typing import Dict, Optional
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
import uvicorn
from models import MetricRequest, Metric, UserStats, DailyReport, SystemMetrics, HealthStatus
from collector import MetricCollector
from reports import ReportGenerator

# Global instances
collector = MetricCollector()
reporter = ReportGenerator()
start_time = time.time()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database on startup."""
    await collector.init_db()
    yield

app = FastAPI(title="Analytics Service", version="1.0.0", lifespan=lifespan)


@app.get("/health", response_model=HealthStatus)
async def health_check():
    """Health check endpoint."""
    try:
        metrics = await collector.get_system_metrics()
        return HealthStatus(uptime_seconds=time.time() - start_time, metrics_count=metrics.total_metrics)
    except Exception as e:
        return JSONResponse(status_code=503, content={"status": "unhealthy", "error": str(e)})

@app.post("/metrics", status_code=201)
async def record_metric(metric_request: MetricRequest, background_tasks: BackgroundTasks):
    """Record a new metric."""
    try:
        metric = Metric(
            type=metric_request.type, value=metric_request.value,
            user_id=metric_request.user_id, metadata=metric_request.metadata
        )
        background_tasks.add_task(collector.record_metric, metric)
        return {"status": "recorded", "timestamp": metric.timestamp.isoformat()}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/metrics/users/{user_id}/stats", response_model=UserStats)
async def get_user_stats(user_id: str, days: int = 7):
    """Get user statistics for specified number of days."""
    try:
        if days < 1 or days > 365:
            raise HTTPException(status_code=400, detail="Days must be between 1 and 365")
        return await collector.get_user_stats(user_id, days)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/metrics/system", response_model=SystemMetrics)
async def get_system_metrics():
    """Get system-wide metrics."""
    try:
        return await collector.get_system_metrics()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/reports/daily", response_model=DailyReport)
async def get_daily_report(date: Optional[str] = None):
    """Generate daily report. Date format: YYYY-MM-DD"""
    try:
        if date:
            datetime.strptime(date, "%Y-%m-%d")
        return await reporter.generate_daily_report(date)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/metrics/batch", status_code=201)
async def record_metrics_batch(metrics: list[MetricRequest], background_tasks: BackgroundTasks):
    """Record multiple metrics in batch."""
    try:
        if len(metrics) > 100:
            raise HTTPException(status_code=400, detail="Batch size cannot exceed 100 metrics")
        for metric_request in metrics:
            metric = Metric(
                type=metric_request.type, value=metric_request.value,
                user_id=metric_request.user_id, metadata=metric_request.metadata
            )
            background_tasks.add_task(collector.record_metric, metric)
        return {"status": "batch_recorded", "count": len(metrics)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/metrics/types")
async def get_metric_types():
    """Get available metric types."""
    return {
        "api_call": "Track API usage", "tool_execution": "MCP tool usage",
        "cost": "Track spending", "session": "User sessions"
    }

@app.delete("/metrics/users/{user_id}")
async def delete_user_metrics(user_id: str):
    """Delete all metrics for a specific user."""
    try:
        import aiosqlite
        async with aiosqlite.connect(collector.db_path) as db:
            cursor = await db.execute("DELETE FROM metrics WHERE user_id = ?", (user_id,))
            await db.commit()
        return {"status": "deleted", "user_id": user_id, "deleted_count": cursor.rowcount}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    """Root endpoint with service information."""
    return {
        "service": "Analytics Service", "version": "1.0.0",
        "endpoints": [
            "POST /metrics - Record metric", "GET /metrics/users/{user_id}/stats - User stats",
            "GET /metrics/system - System metrics", "GET /reports/daily - Daily report",
            "GET /health - Health check"
        ]
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)