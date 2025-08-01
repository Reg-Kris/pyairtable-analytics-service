"""Data models for analytics service."""
from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum

class MetricType(str, Enum):
    """Supported metric types."""
    API_CALL = "api_call"
    TOOL_EXECUTION = "tool_execution"
    COST = "cost"
    SESSION = "session"

class MetricRequest(BaseModel):
    """Request model for recording metrics."""
    type: MetricType
    value: float
    user_id: str
    metadata: Optional[Dict[str, Any]] = None

class Metric(BaseModel):
    """Core metric model."""
    id: Optional[int] = None
    type: MetricType
    value: float
    user_id: str
    metadata: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}


class UserStats(BaseModel):
    """User statistics model."""
    user_id: str
    days: int
    api_calls: int = 0
    tool_executions: int = 0
    total_cost: float = 0.0
    sessions: int = 0
    avg_session_duration: Optional[float] = None
    period_start: datetime
    period_end: datetime

class DailyReport(BaseModel):
    """Daily system report model."""
    date: str
    total_users: int
    total_api_calls: int
    total_tool_executions: int
    total_cost: float
    total_sessions: int
    top_users: list[Dict[str, Any]]
    
class SystemMetrics(BaseModel):
    """System-wide metrics aggregation."""
    total_metrics: int
    active_users: int
    cost_per_user: float
    avg_api_calls_per_user: float
    peak_usage_hour: Optional[int] = None

class HealthStatus(BaseModel):
    """Service health status."""
    status: str = "healthy"
    database_connected: bool = True
    uptime_seconds: float
    metrics_count: int
    last_metric_time: Optional[datetime] = None