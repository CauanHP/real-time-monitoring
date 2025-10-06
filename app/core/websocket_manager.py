"""
WebSocket Manager for Real-time Communication
"""

import json
import asyncio
from typing import List, Dict, Any
from fastapi import WebSocket
from datetime import datetime


class WebSocketManager:
    """Manages WebSocket connections for real-time updates"""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.connection_metadata: Dict[WebSocket, Dict[str, Any]] = {}
    
    async def connect(self, websocket: WebSocket, client_info: Dict[str, Any] = None):
        """Accept a new WebSocket connection"""
        await websocket.accept()
        self.active_connections.append(websocket)
        
        # Store connection metadata
        self.connection_metadata[websocket] = {
            "connected_at": datetime.utcnow().isoformat(),
            "client_info": client_info or {},
            "last_ping": datetime.utcnow().isoformat()
        }
        
        print(f"WebSocket connected. Total connections: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection"""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        
        if websocket in self.connection_metadata:
            del self.connection_metadata[websocket]
        
        print(f"WebSocket disconnected. Total connections: {len(self.active_connections)}")
    
    async def send_personal_message(self, message: str, websocket: WebSocket):
        """Send a message to a specific WebSocket connection"""
        try:
            await websocket.send_text(message)
        except Exception as e:
            print(f"Error sending personal message: {e}")
            self.disconnect(websocket)
    
    async def send_json_message(self, data: Dict[str, Any], websocket: WebSocket):
        """Send a JSON message to a specific WebSocket connection"""
        try:
            await websocket.send_text(json.dumps(data))
        except Exception as e:
            print(f"Error sending JSON message: {e}")
            self.disconnect(websocket)
    
    async def broadcast(self, message: str):
        """Broadcast a message to all connected clients"""
        if not self.active_connections:
            return
        
        # Create a list of tasks for concurrent sending
        tasks = []
        for connection in self.active_connections.copy():
            tasks.append(self.send_personal_message(message, connection))
        
        # Execute all tasks concurrently
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
    
    async def broadcast_json(self, data: Dict[str, Any]):
        """Broadcast a JSON message to all connected clients"""
        if not self.active_connections:
            return
        
        # Create a list of tasks for concurrent sending
        tasks = []
        for connection in self.active_connections.copy():
            tasks.append(self.send_json_message(data, connection))
        
        # Execute all tasks concurrently
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
    
    async def broadcast_to_subscribers(self, channel: str, data: Dict[str, Any]):
        """Broadcast to clients subscribed to a specific channel"""
        subscribers = [
            conn for conn, metadata in self.connection_metadata.items()
            if channel in metadata.get("subscriptions", [])
        ]
        
        if not subscribers:
            return
        
        message_data = {
            "type": "channel_message",
            "channel": channel,
            "data": data,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        tasks = []
        for connection in subscribers:
            tasks.append(self.send_json_message(message_data, connection))
        
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
    
    def subscribe_to_channel(self, websocket: WebSocket, channel: str):
        """Subscribe a WebSocket connection to a channel"""
        if websocket in self.connection_metadata:
            if "subscriptions" not in self.connection_metadata[websocket]:
                self.connection_metadata[websocket]["subscriptions"] = []
            
            if channel not in self.connection_metadata[websocket]["subscriptions"]:
                self.connection_metadata[websocket]["subscriptions"].append(channel)
    
    def unsubscribe_from_channel(self, websocket: WebSocket, channel: str):
        """Unsubscribe a WebSocket connection from a channel"""
        if websocket in self.connection_metadata:
            if "subscriptions" in self.connection_metadata[websocket]:
                if channel in self.connection_metadata[websocket]["subscriptions"]:
                    self.connection_metadata[websocket]["subscriptions"].remove(channel)
    
    async def ping_all_connections(self):
        """Send ping to all connections to check if they're alive"""
        if not self.active_connections:
            return
        
        ping_message = {
            "type": "ping",
            "timestamp": datetime.utcnow().isoformat()
        }
        
        tasks = []
        for connection in self.active_connections.copy():
            tasks.append(self.send_json_message(ping_message, connection))
        
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
    
    def get_connection_count(self) -> int:
        """Get the number of active connections"""
        return len(self.active_connections)
    
    def get_connection_info(self) -> List[Dict[str, Any]]:
        """Get information about all active connections"""
        connections_info = []
        for websocket, metadata in self.connection_metadata.items():
            connections_info.append({
                "connected_at": metadata["connected_at"],
                "client_info": metadata["client_info"],
                "subscriptions": metadata.get("subscriptions", []),
                "last_ping": metadata["last_ping"]
            })
        return connections_info
    
    async def cleanup_dead_connections(self):
        """Remove dead connections from the active list"""
        dead_connections = []
        
        for connection in self.active_connections:
            try:
                # Try to send a ping to check if connection is alive
                await connection.ping()
            except Exception:
                dead_connections.append(connection)
        
        # Remove dead connections
        for connection in dead_connections:
            self.disconnect(connection)
        
        if dead_connections:
            print(f"Cleaned up {len(dead_connections)} dead connections")
    
    async def send_metrics_update(self, metrics: Dict[str, Any]):
        """Send metrics update to all connected clients"""
        message = {
            "type": "metrics_update",
            "data": metrics,
            "timestamp": datetime.utcnow().isoformat()
        }
        await self.broadcast_json(message)
    
    async def send_alert_notification(self, alert: Dict[str, Any]):
        """Send alert notification to all connected clients"""
        message = {
            "type": "alert_notification",
            "data": alert,
            "timestamp": datetime.utcnow().isoformat()
        }
        await self.broadcast_json(message)
    
    async def send_system_status(self, status: Dict[str, Any]):
        """Send system status update to all connected clients"""
        message = {
            "type": "system_status",
            "data": status,
            "timestamp": datetime.utcnow().isoformat()
        }
        await self.broadcast_json(message)

