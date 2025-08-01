"""Report generation utilities."""
import aiosqlite
from datetime import datetime, timedelta
from models import DailyReport

class ReportGenerator:
    """Generates analytics reports."""
    
    def __init__(self, db_path: str = "analytics.db"):
        self.db_path = db_path
    
    async def generate_daily_report(self, date: str = None) -> DailyReport:
        """Generate daily system report."""
        if not date:
            date = datetime.utcnow().strftime("%Y-%m-%d")
        start_time = datetime.strptime(date, "%Y-%m-%d")
        end_time = start_time + timedelta(days=1)
        
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("""SELECT COUNT(DISTINCT user_id) as users,
                COUNT(CASE WHEN type = 'api_call' THEN 1 END) as api_calls,
                COUNT(CASE WHEN type = 'tool_execution' THEN 1 END) as tools,
                SUM(CASE WHEN type = 'cost' THEN value ELSE 0 END) as cost,
                COUNT(CASE WHEN type = 'session' THEN 1 END) as sessions
                FROM metrics WHERE timestamp >= ? AND timestamp < ?""", (start_time, end_time))
            users, api_calls, tools, cost, sessions = await cursor.fetchone()
            
            cursor = await db.execute("""SELECT user_id, COUNT(*) as count FROM metrics 
                WHERE timestamp >= ? AND timestamp < ? AND type = 'api_call'
                GROUP BY user_id ORDER BY count DESC LIMIT 5""", (start_time, end_time))
            top_users = [{"user_id": uid, "api_calls": count} for uid, count in await cursor.fetchall()]
            
            return DailyReport(
                date=date, total_users=users or 0, total_api_calls=api_calls or 0,
                total_tool_executions=tools or 0, total_cost=cost or 0.0,
                total_sessions=sessions or 0, top_users=top_users
            )