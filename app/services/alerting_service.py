"""
Advanced Alerting Service for Real-time Monitoring
"""

import asyncio
import json
import smtplib
import requests
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import redis.asyncio as redis
from app.core.config import settings


class AlertingService:
    """Advanced alerting service with multiple notification channels"""
    
    def __init__(self):
        self.redis_client = None
        self.alert_rules = {}
        self.notification_channels = {
            "email": self.send_email_alert,
            "slack": self.send_slack_alert,
            "webhook": self.send_webhook_alert,
            "sms": self.send_sms_alert
        }
        self.alert_history = []
        self.is_running = False
        self.alert_cooldowns = {}  # Prevent spam alerts
    
    async def initialize(self):
        """Initialize the alerting service"""
        self.redis_client = redis.from_url(settings.REDIS_URL)
        self.is_running = True
        await self.load_alert_rules()
    
    async def start_monitoring(self):
        """Start the alerting monitoring loop"""
        await self.initialize()
        while self.is_running:
            try:
                await self.check_alerts()
                await asyncio.sleep(10)  # Check every 10 seconds
            except Exception as e:
                print(f"Error in alerting loop: {e}")
                await asyncio.sleep(10)
    
    async def stop_monitoring(self):
        """Stop the alerting service"""
        self.is_running = False
        if self.redis_client:
            await self.redis_client.close()
    
    async def load_alert_rules(self):
        """Load alert rules from configuration"""
        # Default alert rules
        self.alert_rules = {
            "cpu_high": {
                "condition": "cpu.usage_percent > 80",
                "severity": "warning",
                "channels": ["email", "slack"],
                "cooldown": 300,  # 5 minutes
                "message": "High CPU usage detected"
            },
            "memory_high": {
                "condition": "memory.usage_percent > 85",
                "severity": "warning",
                "channels": ["email", "slack"],
                "cooldown": 300,
                "message": "High memory usage detected"
            },
            "disk_high": {
                "condition": "disk.usage_percent > 90",
                "severity": "critical",
                "channels": ["email", "slack", "webhook"],
                "cooldown": 600,  # 10 minutes
                "message": "Critical disk usage detected"
            },
            "service_down": {
                "condition": "service.status == 'down'",
                "severity": "critical",
                "channels": ["email", "slack", "sms"],
                "cooldown": 60,  # 1 minute
                "message": "Service is down"
            },
            "error_rate_high": {
                "condition": "api.error_rate > 5",
                "severity": "warning",
                "channels": ["email", "slack"],
                "cooldown": 300,
                "message": "High error rate detected"
            }
        }
    
    async def check_alerts(self):
        """Check for alert conditions"""
        try:
            # Get latest metrics
            if self.redis_client:
                metrics_json = await self.redis_client.get("metrics:latest")
                if not metrics_json:
                    return
                
                metrics = json.loads(metrics_json)
                
                # Check each alert rule
                for rule_name, rule in self.alert_rules.items():
                    if await self.evaluate_condition(rule["condition"], metrics):
                        await self.trigger_alert(rule_name, rule, metrics)
        
        except Exception as e:
            print(f"Error checking alerts: {e}")
    
    async def evaluate_condition(self, condition: str, metrics: Dict[str, Any]) -> bool:
        """Evaluate alert condition against metrics"""
        try:
            # Simple condition evaluator
            # This is a basic implementation - in production, use a proper expression evaluator
            
            if "cpu.usage_percent >" in condition:
                threshold = float(condition.split(">")[1].strip())
                return metrics.get("cpu", {}).get("usage_percent", 0) > threshold
            
            elif "memory.usage_percent >" in condition:
                threshold = float(condition.split(">")[1].strip())
                return metrics.get("memory", {}).get("usage_percent", 0) > threshold
            
            elif "disk.usage_percent >" in condition:
                threshold = float(condition.split(">")[1].strip())
                return metrics.get("disk", {}).get("usage_percent", 0) > threshold
            
            elif "api.error_rate >" in condition:
                threshold = float(condition.split(">")[1].strip())
                return metrics.get("api", {}).get("error_rate", 0) > threshold
            
            return False
        
        except Exception as e:
            print(f"Error evaluating condition: {e}")
            return False
    
    async def trigger_alert(self, rule_name: str, rule: Dict[str, Any], metrics: Dict[str, Any]):
        """Trigger an alert"""
        # Check cooldown
        if await self.is_in_cooldown(rule_name):
            return
        
        # Create alert
        alert = {
            "id": f"{rule_name}_{int(datetime.utcnow().timestamp())}",
            "rule_name": rule_name,
            "severity": rule["severity"],
            "message": rule["message"],
            "timestamp": datetime.utcnow().isoformat(),
            "metrics": metrics,
            "acknowledged": False,
            "channels_sent": []
        }
        
        # Send notifications
        for channel in rule["channels"]:
            try:
                success = await self.send_notification(channel, alert)
                if success:
                    alert["channels_sent"].append(channel)
            except Exception as e:
                print(f"Error sending {channel} notification: {e}")
        
        # Store alert
        await self.store_alert(alert)
        
        # Set cooldown
        await self.set_cooldown(rule_name, rule["cooldown"])
    
    async def send_notification(self, channel: str, alert: Dict[str, Any]) -> bool:
        """Send notification through specified channel"""
        if channel in self.notification_channels:
            return await self.notification_channels[channel](alert)
        return False
    
    async def send_email_alert(self, alert: Dict[str, Any]) -> bool:
        """Send email alert"""
        try:
            # Email configuration would come from settings
            smtp_server = "smtp.gmail.com"
            smtp_port = 587
            sender_email = "alerts@yourcompany.com"
            sender_password = "your_password"
            recipient_email = "admin@yourcompany.com"
            
            # Create message
            msg = MIMEMultipart()
            msg['From'] = sender_email
            msg['To'] = recipient_email
            msg['Subject'] = f"[{alert['severity'].upper()}] {alert['message']}"
            
            # Create body
            body = f"""
            Alert Details:
            - Rule: {alert['rule_name']}
            - Severity: {alert['severity']}
            - Message: {alert['message']}
            - Timestamp: {alert['timestamp']}
            
            System Metrics:
            {json.dumps(alert['metrics'], indent=2)}
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Send email
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(sender_email, sender_password)
            text = msg.as_string()
            server.sendmail(sender_email, recipient_email, text)
            server.quit()
            
            return True
        
        except Exception as e:
            print(f"Error sending email alert: {e}")
            return False
    
    async def send_slack_alert(self, alert: Dict[str, Any]) -> bool:
        """Send Slack alert"""
        try:
            webhook_url = "https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK"
            
            # Create Slack message
            color = {
                "critical": "danger",
                "warning": "warning",
                "info": "good"
            }.get(alert["severity"], "good")
            
            payload = {
                "attachments": [
                    {
                        "color": color,
                        "title": f"[{alert['severity'].upper()}] {alert['message']}",
                        "fields": [
                            {
                                "title": "Rule",
                                "value": alert["rule_name"],
                                "short": True
                            },
                            {
                                "title": "Timestamp",
                                "value": alert["timestamp"],
                                "short": True
                            }
                        ],
                        "footer": "Monitoring System",
                        "ts": int(datetime.utcnow().timestamp())
                    }
                ]
            }
            
            response = requests.post(webhook_url, json=payload)
            return response.status_code == 200
        
        except Exception as e:
            print(f"Error sending Slack alert: {e}")
            return False
    
    async def send_webhook_alert(self, alert: Dict[str, Any]) -> bool:
        """Send webhook alert"""
        try:
            webhook_url = "https://your-webhook-endpoint.com/alerts"
            
            payload = {
                "alert": alert,
                "source": "monitoring_system"
            }
            
            response = requests.post(webhook_url, json=payload, timeout=10)
            return response.status_code == 200
        
        except Exception as e:
            print(f"Error sending webhook alert: {e}")
            return False
    
    async def send_sms_alert(self, alert: Dict[str, Any]) -> bool:
        """Send SMS alert (using Twilio or similar service)"""
        try:
            # This would integrate with Twilio or similar SMS service
            # For now, just log the SMS alert
            print(f"SMS Alert: {alert['message']}")
            return True
        
        except Exception as e:
            print(f"Error sending SMS alert: {e}")
            return False
    
    async def store_alert(self, alert: Dict[str, Any]):
        """Store alert in Redis and database"""
        try:
            if self.redis_client:
                # Store in Redis
                await self.redis_client.lpush("alerts:history", json.dumps(alert))
                await self.redis_client.ltrim("alerts:history", 0, 999)  # Keep last 1000 alerts
                
                # Store active alerts
                if not alert.get("acknowledged", False):
                    await self.redis_client.lpush("alerts:active", json.dumps(alert))
                    await self.redis_client.ltrim("alerts:active", 0, 99)  # Keep last 100 active alerts
        
        except Exception as e:
            print(f"Error storing alert: {e}")
    
    async def get_active_alerts(self) -> List[Dict[str, Any]]:
        """Get currently active alerts"""
        try:
            if self.redis_client:
                alerts_json = await self.redis_client.lrange("alerts:active", 0, -1)
                return [json.loads(alert) for alert in alerts_json]
        except Exception as e:
            print(f"Error getting active alerts: {e}")
        return []
    
    async def get_recent_alerts(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent alerts"""
        try:
            if self.redis_client:
                alerts_json = await self.redis_client.lrange("alerts:history", 0, limit - 1)
                return [json.loads(alert) for alert in alerts_json]
        except Exception as e:
            print(f"Error getting recent alerts: {e}")
        return []
    
    async def acknowledge_alert(self, alert_id: str) -> bool:
        """Acknowledge an alert"""
        try:
            if self.redis_client:
                # Get all active alerts
                alerts_json = await self.redis_client.lrange("alerts:active", 0, -1)
                alerts = [json.loads(alert) for alert in alerts_json]
                
                # Find and acknowledge the alert
                for i, alert in enumerate(alerts):
                    if alert["id"] == alert_id:
                        alert["acknowledged"] = True
                        alert["acknowledged_at"] = datetime.utcnow().isoformat()
                        
                        # Update in Redis
                        await self.redis_client.lset("alerts:active", i, json.dumps(alert))
                        return True
                
                return False
        except Exception as e:
            print(f"Error acknowledging alert: {e}")
            return False
    
    async def is_in_cooldown(self, rule_name: str) -> bool:
        """Check if rule is in cooldown period"""
        try:
            if self.redis_client:
                cooldown_key = f"alert_cooldown:{rule_name}"
                cooldown_end = await self.redis_client.get(cooldown_key)
                
                if cooldown_end:
                    cooldown_end_time = datetime.fromisoformat(cooldown_end)
                    return datetime.utcnow() < cooldown_end_time
        except Exception as e:
            print(f"Error checking cooldown: {e}")
        return False
    
    async def set_cooldown(self, rule_name: str, cooldown_seconds: int):
        """Set cooldown period for a rule"""
        try:
            if self.redis_client:
                cooldown_key = f"alert_cooldown:{rule_name}"
                cooldown_end = datetime.utcnow() + timedelta(seconds=cooldown_seconds)
                await self.redis_client.setex(cooldown_key, cooldown_seconds, cooldown_end.isoformat())
        except Exception as e:
            print(f"Error setting cooldown: {e}")
    
    async def add_alert_rule(self, rule_name: str, rule: Dict[str, Any]):
        """Add a new alert rule"""
        self.alert_rules[rule_name] = rule
    
    async def remove_alert_rule(self, rule_name: str):
        """Remove an alert rule"""
        if rule_name in self.alert_rules:
            del self.alert_rules[rule_name]
    
    async def get_alert_rules(self) -> Dict[str, Any]:
        """Get all alert rules"""
        return self.alert_rules.copy()
    
    async def get_alert_statistics(self) -> Dict[str, Any]:
        """Get alert statistics"""
        try:
            if self.redis_client:
                active_count = await self.redis_client.llen("alerts:active")
                total_count = await self.redis_client.llen("alerts:history")
                
                # Get alerts by severity
                alerts_json = await self.redis_client.lrange("alerts:history", 0, -1)
                alerts = [json.loads(alert) for alert in alerts_json]
                
                severity_counts = {}
                for alert in alerts:
                    severity = alert.get("severity", "unknown")
                    severity_counts[severity] = severity_counts.get(severity, 0) + 1
                
                return {
                    "active_alerts": active_count,
                    "total_alerts": total_count,
                    "severity_breakdown": severity_counts,
                    "rules_count": len(self.alert_rules)
                }
        except Exception as e:
            print(f"Error getting alert statistics: {e}")
        return {}

