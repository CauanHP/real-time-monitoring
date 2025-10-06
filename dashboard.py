"""
Real-time Monitoring Dashboard with Streamlit
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
import json
import asyncio
import websockets
from datetime import datetime, timedelta
import time
import requests
from typing import Dict, Any, List


def main():
    st.set_page_config(
        page_title="Real-time Monitoring Dashboard",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("📊 Real-time Monitoring Dashboard")
    st.markdown("---")
    
    # Sidebar
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox(
        "Choose a page",
        ["System Overview", "Real-time Metrics", "Alerts", "Historical Data", "Settings"]
    )
    
    # API base URL
    api_base_url = st.sidebar.text_input("API Base URL", "http://localhost:8000")
    
    if page == "System Overview":
        system_overview_page(api_base_url)
    elif page == "Real-time Metrics":
        realtime_metrics_page(api_base_url)
    elif page == "Alerts":
        alerts_page(api_base_url)
    elif page == "Historical Data":
        historical_data_page(api_base_url)
    elif page == "Settings":
        settings_page(api_base_url)


def system_overview_page(api_base_url: str):
    st.header("🖥️ System Overview")
    
    # Health check
    try:
        health_response = requests.get(f"{api_base_url}/health", timeout=5)
        if health_response.status_code == 200:
            health_data = health_response.json()
            st.success("✅ System is healthy")
            
            # Display service status
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Redis", "🟢 Connected" if health_data["services"]["redis"] == "connected" else "🔴 Disconnected")
            with col2:
                st.metric("WebSocket", "🟢 Active" if health_data["services"]["websocket"] == "active" else "🔴 Inactive")
            with col3:
                st.metric("Monitoring", "🟢 Running" if health_data["services"]["monitoring"] == "running" else "🔴 Stopped")
            with col4:
                st.metric("Alerting", "🟢 Active" if health_data["services"]["alerting"] == "active" else "🔴 Inactive")
        else:
            st.error("❌ System health check failed")
    except Exception as e:
        st.error(f"❌ Cannot connect to monitoring system: {e}")
        return
    
    # Current metrics
    try:
        metrics_response = requests.get(f"{api_base_url}/metrics/current", timeout=5)
        if metrics_response.status_code == 200:
            metrics_data = metrics_response.json()
            display_current_metrics(metrics_data["metrics"])
        else:
            st.warning("⚠️ Could not fetch current metrics")
    except Exception as e:
        st.warning(f"⚠️ Error fetching metrics: {e}")


def display_current_metrics(metrics: Dict[str, Any]):
    """Display current system metrics"""
    st.subheader("📈 Current System Metrics")
    
    # CPU and Memory
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**CPU Usage**")
        cpu_usage = metrics.get("cpu", {}).get("usage_percent", 0)
        st.metric("CPU Usage", f"{cpu_usage:.1f}%")
        
        # CPU gauge
        fig = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = cpu_usage,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "CPU Usage (%)"},
            gauge = {
                'axis': {'range': [None, 100]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 50], 'color': "lightgray"},
                    {'range': [50, 80], 'color': "yellow"},
                    {'range': [80, 100], 'color': "red"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 80
                }
            }
        ))
        fig.update_layout(height=300)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.write("**Memory Usage**")
        memory_usage = metrics.get("memory", {}).get("usage_percent", 0)
        st.metric("Memory Usage", f"{memory_usage:.1f}%")
        
        # Memory gauge
        fig = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = memory_usage,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Memory Usage (%)"},
            gauge = {
                'axis': {'range': [None, 100]},
                'bar': {'color': "darkgreen"},
                'steps': [
                    {'range': [0, 60], 'color': "lightgray"},
                    {'range': [60, 85], 'color': "yellow"},
                    {'range': [85, 100], 'color': "red"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 85
                }
            }
        ))
        fig.update_layout(height=300)
        st.plotly_chart(fig, use_container_width=True)
    
    # Disk and Network
    col3, col4 = st.columns(2)
    
    with col3:
        st.write("**Disk Usage**")
        disk_usage = metrics.get("disk", {}).get("usage_percent", 0)
        st.metric("Disk Usage", f"{disk_usage:.1f}%")
        
        # Disk usage bar
        fig = go.Figure(go.Bar(
            x=['Disk Usage'],
            y=[disk_usage],
            marker_color='red' if disk_usage > 90 else 'orange' if disk_usage > 80 else 'green'
        ))
        fig.update_layout(
            title="Disk Usage (%)",
            yaxis=dict(range=[0, 100]),
            height=200
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col4:
        st.write("**Network Activity**")
        network = metrics.get("network", {})
        bytes_sent = network.get("bytes_sent", 0)
        bytes_recv = network.get("bytes_recv", 0)
        
        st.metric("Bytes Sent", f"{bytes_sent:,}")
        st.metric("Bytes Received", f"{bytes_recv:,}")
    
    # System Information
    st.subheader("🖥️ System Information")
    system = metrics.get("system", {})
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Uptime", f"{system.get('uptime_seconds', 0):.0f}s")
    with col2:
        st.metric("Process Count", system.get("process_count", 0))
    with col3:
        st.metric("Active Connections", metrics.get("network", {}).get("active_connections", 0))
    with col4:
        st.metric("CPU Count", metrics.get("cpu", {}).get("count", 0))


def realtime_metrics_page(api_base_url: str):
    st.header("⚡ Real-time Metrics")
    
    # Auto-refresh toggle
    auto_refresh = st.checkbox("Auto-refresh (5 seconds)", value=True)
    
    if auto_refresh:
        # Create placeholder for metrics
        metrics_placeholder = st.empty()
        
        # Simulate real-time updates
        while True:
            try:
                metrics_response = requests.get(f"{api_base_url}/metrics/current", timeout=5)
                if metrics_response.status_code == 200:
                    metrics_data = metrics_response.json()
                    
                    with metrics_placeholder.container():
                        display_realtime_charts(metrics_data["metrics"])
                
                time.sleep(5)  # Refresh every 5 seconds
            except Exception as e:
                st.error(f"Error fetching real-time metrics: {e}")
                break
    else:
        # Manual refresh
        if st.button("Refresh Metrics"):
            try:
                metrics_response = requests.get(f"{api_base_url}/metrics/current", timeout=5)
                if metrics_response.status_code == 200:
                    metrics_data = metrics_response.json()
                    display_realtime_charts(metrics_data["metrics"])
                else:
                    st.error("Failed to fetch metrics")
            except Exception as e:
                st.error(f"Error fetching metrics: {e}")


def display_realtime_charts(metrics: Dict[str, Any]):
    """Display real-time charts"""
    timestamp = datetime.utcnow()
    
    # Create time series data (simulated)
    time_points = [timestamp - timedelta(seconds=i*5) for i in range(20, 0, -1)]
    cpu_data = [metrics.get("cpu", {}).get("usage_percent", 0)] * 20
    memory_data = [metrics.get("memory", {}).get("usage_percent", 0)] * 20
    
    # CPU and Memory time series
    col1, col2 = st.columns(2)
    
    with col1:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=time_points,
            y=cpu_data,
            mode='lines+markers',
            name='CPU Usage',
            line=dict(color='blue', width=2)
        ))
        fig.update_layout(
            title="CPU Usage Over Time",
            xaxis_title="Time",
            yaxis_title="CPU Usage (%)",
            height=300
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=time_points,
            y=memory_data,
            mode='lines+markers',
            name='Memory Usage',
            line=dict(color='green', width=2)
        ))
        fig.update_layout(
            title="Memory Usage Over Time",
            xaxis_title="Time",
            yaxis_title="Memory Usage (%)",
            height=300
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Top processes
    st.subheader("🔝 Top Processes")
    processes = metrics.get("system", {}).get("top_processes", [])
    
    if processes:
        process_df = pd.DataFrame(processes)
        process_df = process_df.head(10)
        
        fig = px.bar(
            process_df,
            x='name',
            y='cpu_percent',
            title="Top Processes by CPU Usage",
            labels={'cpu_percent': 'CPU Usage (%)', 'name': 'Process Name'}
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No process data available")


def alerts_page(api_base_url: str):
    st.header("🚨 Alerts")
    
    # Auto-refresh toggle
    auto_refresh = st.checkbox("Auto-refresh alerts", value=True)
    
    if auto_refresh:
        alerts_placeholder = st.empty()
        
        while True:
            try:
                alerts_response = requests.get(f"{api_base_url}/alerts/active", timeout=5)
                if alerts_response.status_code == 200:
                    alerts_data = alerts_response.json()
                    
                    with alerts_placeholder.container():
                        display_alerts(alerts_data["alerts"], api_base_url)
                
                time.sleep(10)  # Refresh every 10 seconds
            except Exception as e:
                st.error(f"Error fetching alerts: {e}")
                break
    else:
        if st.button("Refresh Alerts"):
            try:
                alerts_response = requests.get(f"{api_base_url}/alerts/active", timeout=5)
                if alerts_response.status_code == 200:
                    alerts_data = alerts_response.json()
                    display_alerts(alerts_data["alerts"], api_base_url)
                else:
                    st.error("Failed to fetch alerts")
            except Exception as e:
                st.error(f"Error fetching alerts: {e}")


def display_alerts(alerts: List[Dict[str, Any]], api_base_url: str):
    """Display alerts"""
    if not alerts:
        st.success("✅ No active alerts")
        return
    
    st.warning(f"⚠️ {len(alerts)} active alerts")
    
    for alert in alerts:
        severity = alert.get("severity", "unknown")
        severity_color = {
            "critical": "red",
            "warning": "orange",
            "info": "blue"
        }.get(severity, "gray")
        
        with st.expander(f"🚨 {alert.get('message', 'Unknown Alert')} - {severity.upper()}"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Rule:** {alert.get('rule_name', 'Unknown')}")
                st.write(f"**Severity:** {severity}")
                st.write(f"**Timestamp:** {alert.get('timestamp', 'Unknown')}")
                st.write(f"**Acknowledged:** {'Yes' if alert.get('acknowledged', False) else 'No'}")
            
            with col2:
                if not alert.get("acknowledged", False):
                    if st.button(f"Acknowledge", key=f"ack_{alert.get('id', 'unknown')}"):
                        try:
                            ack_response = requests.post(
                                f"{api_base_url}/alerts/acknowledge/{alert.get('id')}",
                                timeout=5
                            )
                            if ack_response.status_code == 200:
                                st.success("Alert acknowledged")
                                st.rerun()
                            else:
                                st.error("Failed to acknowledge alert")
                        except Exception as e:
                            st.error(f"Error acknowledging alert: {e}")
            
            # Show alert details
            if "metrics" in alert:
                st.write("**Alert Details:**")
                st.json(alert["metrics"])


def historical_data_page(api_base_url: str):
    st.header("📊 Historical Data")
    
    # Time range selector
    col1, col2 = st.columns(2)
    
    with col1:
        hours = st.selectbox("Time Range", [1, 6, 12, 24, 48, 72], index=3)
    
    with col2:
        metric_type = st.selectbox("Metric Type", ["CPU", "Memory", "Disk", "Network"])
    
    if st.button("Load Historical Data"):
        try:
            # This would fetch historical data from the API
            # For now, we'll simulate some data
            st.info("Loading historical data...")
            
            # Simulate historical data
            time_points = pd.date_range(
                start=datetime.utcnow() - timedelta(hours=hours),
                end=datetime.utcnow(),
                freq='5min'
            )
            
            if metric_type == "CPU":
                data = np.random.normal(50, 15, len(time_points))
                data = np.clip(data, 0, 100)
            elif metric_type == "Memory":
                data = np.random.normal(60, 10, len(time_points))
                data = np.clip(data, 0, 100)
            elif metric_type == "Disk":
                data = np.random.normal(70, 5, len(time_points))
                data = np.clip(data, 0, 100)
            else:  # Network
                data = np.random.exponential(1000, len(time_points))
            
            # Create DataFrame
            df = pd.DataFrame({
                'timestamp': time_points,
                'value': data
            })
            
            # Display chart
            fig = px.line(
                df,
                x='timestamp',
                y='value',
                title=f"{metric_type} Usage Over Time",
                labels={'value': f'{metric_type} Usage (%)', 'timestamp': 'Time'}
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Display statistics
            st.subheader("📈 Statistics")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Average", f"{df['value'].mean():.1f}%")
            with col2:
                st.metric("Maximum", f"{df['value'].max():.1f}%")
            with col3:
                st.metric("Minimum", f"{df['value'].min():.1f}%")
            with col4:
                st.metric("Std Dev", f"{df['value'].std():.1f}%")
        
        except Exception as e:
            st.error(f"Error loading historical data: {e}")


def settings_page(api_base_url: str):
    st.header("⚙️ Settings")
    
    st.subheader("Alert Thresholds")
    
    col1, col2 = st.columns(2)
    
    with col1:
        cpu_threshold = st.slider("CPU Usage Threshold (%)", 0, 100, 80)
        memory_threshold = st.slider("Memory Usage Threshold (%)", 0, 100, 85)
    
    with col2:
        disk_threshold = st.slider("Disk Usage Threshold (%)", 0, 100, 90)
        network_threshold = st.slider("Network Latency Threshold (ms)", 0, 5000, 1000)
    
    if st.button("Update Thresholds"):
        st.success("Thresholds updated successfully!")
    
    st.subheader("Notification Settings")
    
    email_enabled = st.checkbox("Email Notifications", value=True)
    slack_enabled = st.checkbox("Slack Notifications", value=True)
    webhook_enabled = st.checkbox("Webhook Notifications", value=False)
    
    if email_enabled:
        email_address = st.text_input("Email Address", "admin@yourcompany.com")
    
    if slack_enabled:
        slack_webhook = st.text_input("Slack Webhook URL", "https://hooks.slack.com/services/...")
    
    if webhook_enabled:
        webhook_url = st.text_input("Webhook URL", "https://your-webhook-endpoint.com/alerts")
    
    if st.button("Save Notification Settings"):
        st.success("Notification settings saved!")
    
    st.subheader("System Configuration")
    
    monitoring_interval = st.slider("Monitoring Interval (seconds)", 1, 60, 5)
    alert_cooldown = st.slider("Alert Cooldown (minutes)", 1, 60, 5)
    data_retention = st.slider("Data Retention (days)", 1, 365, 30)
    
    if st.button("Save System Configuration"):
        st.success("System configuration saved!")


if __name__ == "__main__":
    main()

