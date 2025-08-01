"""Metric collection and aggregation service."""
import aiosqlite
import json
from datetime import datetime, timedelta
from models import Metric, MetricType, UserStats, SystemMetrics

class MetricCollector:
    """Handles metric collection and aggregation."""
    
    def __init__(self, db_path: str = "analytics.db"):
        self.db_path = db_path
    
    async def init_db(self):
        """Initialize database with required tables."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""CREATE TABLE IF NOT EXISTS metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT, type TEXT NOT NULL, value REAL NOT NULL,
                user_id TEXT NOT NULL, metadata TEXT, timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)""")
            await db.execute("CREATE INDEX IF NOT EXISTS idx_user_id ON metrics(user_id)")
            await db.execute("CREATE INDEX IF NOT EXISTS idx_timestamp ON metrics(timestamp)")
            await db.execute("CREATE INDEX IF NOT EXISTS idx_type ON metrics(type)")
            await db.commit()
    
    async def record_metric(self, metric: Metric) -> int:
        """Store a metric in the database."""
        async with aiosqlite.connect(self.db_path) as db:
            metadata_json = json.dumps(metric.metadata) if metric.metadata else None
            cursor = await db.execute(
                "INSERT INTO metrics (type, value, user_id, metadata, timestamp) VALUES (?, ?, ?, ?, ?)",
                (metric.type.value, metric.value, metric.user_id, metadata_json, metric.timestamp))
            await db.commit()
            return cursor.lastrowid
    
    async def get_user_stats(self, user_id: str, days: int = 7) -> UserStats:
        """Get aggregated stats for a user over specified days."""
        start_date = datetime.utcnow() - timedelta(days=days)
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("""SELECT type, COUNT(*), SUM(value) FROM metrics 
                WHERE user_id = ? AND timestamp >= ? GROUP BY type""", (user_id, start_date))
            rows = await cursor.fetchall()
            stats = UserStats(user_id=user_id, days=days, period_start=start_date, period_end=datetime.utcnow())
            for type_name, count, total_value in rows:
                if type_name == MetricType.API_CALL:
                    stats.api_calls = count
                elif type_name == MetricType.TOOL_EXECUTION:
                    stats.tool_executions = count
                elif type_name == MetricType.COST:
                    stats.total_cost = total_value or 0.0
                elif type_name == MetricType.SESSION:
                    stats.sessions = count
                    stats.avg_session_duration = (total_value / count) if count > 0 else None
            return stats
    
    async def get_system_metrics(self) -> SystemMetrics:
        """Get system-wide metrics."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("SELECT COUNT(*) FROM metrics")
            total_metrics = (await cursor.fetchone())[0]
            yesterday = datetime.utcnow() - timedelta(days=1)
            cursor = await db.execute("SELECT COUNT(DISTINCT user_id) FROM metrics WHERE timestamp >= ?", (yesterday,))
            active_users = (await cursor.fetchone())[0]
            cursor = await db.execute("""SELECT AVG(cost_sum) as avg_cost, AVG(api_calls) as avg_api_calls FROM (
                SELECT user_id, SUM(CASE WHEN type = 'cost' THEN value ELSE 0 END) as cost_sum,
                COUNT(CASE WHEN type = 'api_call' THEN 1 END) as api_calls FROM metrics GROUP BY user_id)""")
            row = await cursor.fetchone()
            avg_cost, avg_api_calls = row if row else (0.0, 0.0)
            return SystemMetrics(
                total_metrics=total_metrics, active_users=active_users,
                cost_per_user=avg_cost or 0.0, avg_api_calls_per_user=avg_api_calls or 0.0)