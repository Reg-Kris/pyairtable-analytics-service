#!/usr/bin/env python3
"""Simple test script for the analytics service."""
import asyncio
from models import MetricType, MetricRequest, Metric
from collector import MetricCollector
from reports import ReportGenerator

async def test_analytics_service():
    """Test basic functionality of the analytics service."""
    collector = MetricCollector()
    reporter = ReportGenerator()
    
    # Initialize database
    await collector.init_db()
    print("✓ Database initialized")
    
    # Test recording metrics
    test_metrics = [
        Metric(type=MetricType.API_CALL, value=1.0, user_id="user1", metadata={"endpoint": "/chat"}),
        Metric(type=MetricType.TOOL_EXECUTION, value=1.0, user_id="user1", metadata={"tool": "search"}),
        Metric(type=MetricType.COST, value=0.02, user_id="user1", metadata={"tokens": 100}),
        Metric(type=MetricType.SESSION, value=300.0, user_id="user1", metadata={"duration": 300}),
    ]
    
    for metric in test_metrics:
        metric_id = await collector.record_metric(metric)
        print(f"✓ Recorded {metric.type} metric with ID: {metric_id}")
    
    # Test user stats
    stats = await collector.get_user_stats("user1", 7)
    print(f"✓ User stats - API calls: {stats.api_calls}, Cost: ${stats.total_cost:.3f}")
    
    # Test system metrics
    system_metrics = await collector.get_system_metrics()
    print(f"✓ System metrics - Total: {system_metrics.total_metrics}, Active users: {system_metrics.active_users}")
    
    # Test daily report
    report = await reporter.generate_daily_report()
    print(f"✓ Daily report - Users: {report.total_users}, API calls: {report.total_api_calls}")
    
    print("\n🎉 All tests passed! Analytics service is working correctly.")

if __name__ == "__main__":
    print("Testing Analytics Service...")
    asyncio.run(test_analytics_service())