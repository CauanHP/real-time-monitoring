"""
Advanced Monitoring Service for Real-time System Monitoring
"""

import asyncio
import psutil
import time
import json
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import aiohttp
import redis.asyncio as redis
from app.core.config import settings


class MonitoringService:
    """Advanced monitoring service for system metrics"""
    
    def __init__(self):
        self.redis_client = None
        self.metrics_history = []
        self.alert_thresholds = {
            "cpu_usage": 80.0,
            "memory_usage": 85.0,
            "disk_usage": 90.0,
            "network_latency": 1000.0,  # ms
            "response_time": 5000.0,    # ms
            "error_rate": 5.0           # percentage
        }
        self.monitoring_interval = 5  # seconds
        self.is_running = False
    
    async def initialize(self):
        """Initialize the monitoring service"""
        self.redis_client = redis.from_url(settings.REDIS_URL)
        self.is_running = True
    
    async def start_monitoring(self):
        """Start the monitoring loop"""
        await self.initialize()
        while self.is_running:
            try:
                metrics = await self.collect_system_metrics()
                await self.store_metrics(metrics)
                await self.check_thresholds(metrics)
                await asyncio.sleep(self.monitoring_interval)
            except Exception as e:
                print(f"Error in monitoring loop: {e}")
                await asyncio.sleep(self.monitoring_interval)
    
    async def stop_monitoring(self):
        """Stop the monitoring service"""
        self.is_running = False
        if self.redis_client:
            await self.redis_client.close()
    
    async def collect_system_metrics(self) -> Dict[str, Any]:
        """Collect comprehensive system metrics"""
        timestamp = datetime.utcnow()
        
        # CPU metrics
        cpu_percent = psutil.cpu_percent(interval=1)
        cpu_count = psutil.cpu_count()
        cpu_freq = psutil.cpu_freq()
        
        # Memory metrics
        memory = psutil.virtual_memory()
        swap = psutil.swap_memory()
        
        # Disk metrics
        disk_usage = psutil.disk_usage('/')
        disk_io = psutil.disk_io_counters()
        
        # Network metrics
        network_io = psutil.net_io_counters()
        network_connections = len(psutil.net_connections())
        
        # Process metrics
        processes = list(psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']))
        top_processes = sorted(processes, key=lambda x: x.info.get('cpu_percent', 0), reverse=True)[:10]
        
        # System load
        load_avg = psutil.getloadavg() if hasattr(psutil, 'getloadavg') else [0, 0, 0]
        
        # Boot time
        boot_time = datetime.fromtimestamp(psutil.boot_time())
        uptime = datetime.utcnow() - boot_time
        
        metrics = {
            "timestamp": timestamp.isoformat(),
            "cpu": {
                "usage_percent": cpu_percent,
                "count": cpu_count,
                "frequency_mhz": cpu_freq.current if cpu_freq else 0,
                "load_average": list(load_avg)
            },
            "memory": {
                "total_gb": round(memory.total / (1024**3), 2),
                "available_gb": round(memory.available / (1024**3), 2),
                "used_gb": round(memory.used / (1024**3), 2),
                "usage_percent": memory.percent,
                "swap_total_gb": round(swap.total / (1024**3), 2),
                "swap_used_gb": round(swap.used / (1024**3), 2),
                "swap_usage_percent": swap.percent
            },
            "disk": {
                "total_gb": round(disk_usage.total / (1024**3), 2),
                "used_gb": round(disk_usage.used / (1024**3), 2),
                "free_gb": round(disk_usage.free / (1024**3), 2),
                "usage_percent": round((disk_usage.used / disk_usage.total) * 100, 2),
                "read_bytes": disk_io.read_bytes if disk_io else 0,
                "write_bytes": disk_io.write_bytes if disk_io else 0
            },
            "network": {
                "bytes_sent": network_io.bytes_sent,
                "bytes_recv": network_io.bytes_recv,
                "packets_sent": network_io.packets_sent,
                "packets_recv": network_io.packets_recv,
                "active_connections": network_connections
            },
            "system": {
                "uptime_seconds": uptime.total_seconds(),
                "boot_time": boot_time.isoformat(),
                "process_count": len(processes),
                "top_processes": [
                    {
                        "pid": p.info.get('pid'),
                        "name": p.info.get('name'),
                        "cpu_percent": p.info.get('cpu_percent', 0),
                        "memory_percent": p.info.get('memory_percent', 0)
                    }
                    for p in top_processes
                ]
            }
        }
        
        return metrics
    
    async def collect_application_metrics(self) -> Dict[str, Any]:
        """Collect application-specific metrics"""
        timestamp = datetime.utcnow()
        
        # Database connections
        db_connections = await self.get_database_metrics()
        
        # Redis metrics
        redis_metrics = await self.get_redis_metrics()
        
        # API metrics
        api_metrics = await self.get_api_metrics()
        
        # Custom business metrics
        business_metrics = await self.get_business_metrics()
        
        return {
            "timestamp": timestamp.isoformat(),
            "database": db_connections,
            "redis": redis_metrics,
            "api": api_metrics,
            "business": business_metrics
        }
    
    async def get_database_metrics(self) -> Dict[str, Any]:
        """Get database connection and performance metrics"""
        try:
            # This would be implemented based on your database
            return {
                "active_connections": 0,
                "max_connections": 100,
                "connection_usage_percent": 0,
                "slow_queries": 0,
                "query_count": 0
            }
        except Exception as e:
            return {"error": str(e)}
    
    async def get_redis_metrics(self) -> Dict[str, Any]:
        """Get Redis metrics"""
        try:
            if self.redis_client:
                info = await self.redis_client.info()
                return {
                    "connected_clients": info.get('connected_clients', 0),
                    "used_memory": info.get('used_memory', 0),
                    "used_memory_percent": info.get('used_memory_percentage', 0),
                    "keyspace_hits": info.get('keyspace_hits', 0),
                    "keyspace_misses": info.get('keyspace_misses', 0),
                    "hit_rate": info.get('keyspace_hits', 0) / max(info.get('keyspace_hits', 0) + info.get('keyspace_misses', 0), 1) * 100
                }
        except Exception as e:
            return {"error": str(e)}
    
    async def get_api_metrics(self) -> Dict[str, Any]:
        """Get API performance metrics"""
        # This would be implemented based on your API monitoring needs
        return {
            "requests_per_minute": 0,
            "average_response_time": 0,
            "error_rate": 0,
            "active_connections": 0
        }
    
    async def get_business_metrics(self) -> Dict[str, Any]:
        """Get business-specific metrics"""
        # This would be implemented based on your business requirements
        return {
            "active_users": 0,
            "transactions_per_minute": 0,
            "revenue": 0,
            "conversion_rate": 0
        }
    
    async def store_metrics(self, metrics: Dict[str, Any]):
        """Store metrics in Redis and database"""
        try:
            # Store in Redis for real-time access
            if self.redis_client:
                await self.redis_client.setex(
                    f"metrics:latest",
                    300,  # 5 minutes TTL
                    json.dumps(metrics)
                )
                
                # Store in time series
                timestamp = metrics["timestamp"]
                await self.redis_client.zadd(
                    "metrics:history",
                    {json.dumps(metrics): time.time()}
                )
                
                # Keep only last 1000 entries
                await self.redis_client.zremrangebyrank("metrics:history", 0, -1001)
        
        except Exception as e:
            print(f"Error storing metrics: {e}")
    
    async def get_metrics_history(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Get metrics history for the specified time period"""
        try:
            if not self.redis_client:
                return []
            
            # Calculate time range
            end_time = time.time()
            start_time = end_time - (hours * 3600)
            
            # Get metrics from Redis
            metrics_data = await self.redis_client.zrangebyscore(
                "metrics:history",
                start_time,
                end_time
            )
            
            return [json.loads(metric) for metric in metrics_data]
        
        except Exception as e:
            print(f"Error getting metrics history: {e}")
            return []
    
    async def check_thresholds(self, metrics: Dict[str, Any]):
        """Check if any metrics exceed thresholds"""
        alerts = []
        
        # Check CPU usage
        if metrics["cpu"]["usage_percent"] > self.alert_thresholds["cpu_usage"]:
            alerts.append({
                "type": "cpu_high",
                "severity": "warning",
                "message": f"High CPU usage: {metrics['cpu']['usage_percent']:.1f}%",
                "value": metrics["cpu"]["usage_percent"],
                "threshold": self.alert_thresholds["cpu_usage"]
            })
        
        # Check memory usage
        if metrics["memory"]["usage_percent"] > self.alert_thresholds["memory_usage"]:
            alerts.append({
                "type": "memory_high",
                "severity": "warning",
                "message": f"High memory usage: {metrics['memory']['usage_percent']:.1f}%",
                "value": metrics["memory"]["usage_percent"],
                "threshold": self.alert_thresholds["memory_usage"]
            })
        
        # Check disk usage
        if metrics["disk"]["usage_percent"] > self.alert_thresholds["disk_usage"]:
            alerts.append({
                "type": "disk_high",
                "severity": "critical",
                "message": f"High disk usage: {metrics['disk']['usage_percent']:.1f}%",
                "value": metrics["disk"]["usage_percent"],
                "threshold": self.alert_thresholds["disk_usage"]
            })
        
        # Store alerts if any
        if alerts:
            await self.store_alerts(alerts)
    
    async def store_alerts(self, alerts: List[Dict[str, Any]]):
        """Store alerts in Redis"""
        try:
            if self.redis_client:
                for alert in alerts:
                    alert["timestamp"] = datetime.utcnow().isoformat()
                    alert["id"] = f"{alert['type']}_{int(time.time())}"
                    
                    await self.redis_client.lpush("alerts:active", json.dumps(alert))
                    await self.redis_client.ltrim("alerts:active", 0, 99)  # Keep last 100 alerts
        
        except Exception as e:
            print(f"Error storing alerts: {e}")
    
    async def get_latest_metrics(self) -> Optional[Dict[str, Any]]:
        """Get the latest metrics"""
        try:
            if self.redis_client:
                metrics_json = await self.redis_client.get("metrics:latest")
                if metrics_json:
                    return json.loads(metrics_json)
        except Exception as e:
            print(f"Error getting latest metrics: {e}")
        return None
    
    def set_alert_threshold(self, metric: str, threshold: float):
        """Set alert threshold for a metric"""
        if metric in self.alert_thresholds:
            self.alert_thresholds[metric] = threshold
    
    def get_alert_thresholds(self) -> Dict[str, float]:
        """Get current alert thresholds"""
        return self.alert_thresholds.copy()

