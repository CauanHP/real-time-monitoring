"""
Real-time Monitoring and Alerting System
Features: Real-time metrics, WebSocket connections, Alerting, Dashboard
"""

from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio
import json
from typing import List, Dict, Any
import redis.asyncio as redis
from datetime import datetime, timedelta

from app.core.config import settings
from app.core.database import get_db
from app.core.redis_client import get_redis
from app.services.monitoring_service import MonitoringService
from app.services.alerting_service import AlertingService
from app.services.metrics_collector import MetricsCollector
from app.api.v1.api import api_router
from app.core.websocket_manager import WebSocketManager


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    app.state.redis = redis.from_url(settings.REDIS_URL)
    app.state.websocket_manager = WebSocketManager()
    app.state.monitoring_service = MonitoringService()
    app.state.alerting_service = AlertingService()
    app.state.metrics_collector = MetricsCollector()
    
    # Start background tasks
    asyncio.create_task(app.state.metrics_collector.start_collection())
    asyncio.create_task(app.state.alerting_service.start_monitoring())
    
    yield
    
    # Shutdown
    await app.state.redis.close()
    await app.state.metrics_collector.stop_collection()
    await app.state.alerting_service.stop_monitoring()


app = FastAPI(
    title="Real-time Monitoring and Alerting System",
    description="A comprehensive monitoring system with real-time metrics, alerting, and dashboards",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router, prefix="/api/v1")


@app.get("/")
async def root():
    return {
        "message": "Real-time Monitoring and Alerting System",
        "version": "1.0.0",
        "features": [
            "Real-time Metrics Collection",
            "WebSocket Live Updates",
            "Intelligent Alerting",
            "Interactive Dashboards",
            "System Health Monitoring"
        ]
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "services": {
            "redis": "connected",
            "websocket": "active",
            "monitoring": "running",
            "alerting": "active"
        }
    }


@app.websocket("/ws/metrics")
async def websocket_metrics(websocket: WebSocket):
    """WebSocket endpoint for real-time metrics"""
    await app.state.websocket_manager.connect(websocket)
    try:
        while True:
            # Send real-time metrics
            metrics = await app.state.metrics_collector.get_current_metrics()
            await websocket.send_text(json.dumps({
                "type": "metrics",
                "data": metrics,
                "timestamp": datetime.utcnow().isoformat()
            }))
            await asyncio.sleep(1)  # Send updates every second
    except WebSocketDisconnect:
        app.state.websocket_manager.disconnect(websocket)


@app.websocket("/ws/alerts")
async def websocket_alerts(websocket: WebSocket):
    """WebSocket endpoint for real-time alerts"""
    await app.state.websocket_manager.connect(websocket)
    try:
        while True:
            # Send any new alerts
            alerts = await app.state.alerting_service.get_recent_alerts()
            if alerts:
                await websocket.send_text(json.dumps({
                    "type": "alerts",
                    "data": alerts,
                    "timestamp": datetime.utcnow().isoformat()
                }))
            await asyncio.sleep(5)  # Check for alerts every 5 seconds
    except WebSocketDisconnect:
        app.state.websocket_manager.disconnect(websocket)


@app.get("/metrics/current")
async def get_current_metrics():
    """Get current system metrics"""
    metrics = await app.state.metrics_collector.get_current_metrics()
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "metrics": metrics
    }


@app.get("/alerts/active")
async def get_active_alerts():
    """Get currently active alerts"""
    alerts = await app.state.alerting_service.get_active_alerts()
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "alerts": alerts
    }


@app.post("/alerts/acknowledge/{alert_id}")
async def acknowledge_alert(alert_id: str):
    """Acknowledge an alert"""
    success = await app.state.alerting_service.acknowledge_alert(alert_id)
    if not success:
        raise HTTPException(status_code=404, detail="Alert not found")
    return {"message": "Alert acknowledged", "alert_id": alert_id}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )

