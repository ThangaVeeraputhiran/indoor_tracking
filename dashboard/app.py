"""
Real-time visualization dashboard using Streamlit
Connects to MQTT to receive position updates from server
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import paho.mqtt.client as mqtt
import json
from pathlib import Path
from datetime import datetime
import threading
import time
import queue

# Page config
st.set_page_config(
    page_title="Indoor Position Tracking",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'mqtt_client' not in st.session_state:
    st.session_state.mqtt_client = None

@st.cache_resource
def get_msg_queue():
    """Shared queue for MQTT messages across reruns"""
    return queue.Queue()

def start_mqtt_client(broker="localhost", port=1883):
    """Create and maintain a persistent MQTT client"""
    if st.session_state.mqtt_client is not None:
        return st.session_state.mqtt_client

    msg_queue = get_msg_queue()

    def mqtt_on_connect(client, userdata, flags, rc):
        if rc == 0:
            client.subscribe("indoor/position/result")
            print("✓ MQTT Connected and subscribed")
        else:
            print(f"✗ MQTT Connection failed with code {rc}")

    def mqtt_on_message(client, userdata, msg):
        try:
            data = json.loads(msg.payload.decode())
            msg_queue.put(data)
        except Exception as e:
            print(f"Error parsing message: {e}")

    client = mqtt.Client()
    client.on_connect = mqtt_on_connect
    client.on_message = mqtt_on_message

    try:
        client.connect(broker, port, 60)
        client.loop_start()
        time.sleep(0.5)
        st.session_state.mqtt_client = client
        return client
    except Exception as e:
        print(f"Failed to connect to MQTT: {e}")
        return None

def load_position_data(filepath: str):
    """Load historical position data from CSV file"""
    try:
        df = pd.read_csv(filepath)
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
        return df
    except Exception as e:
        print(f"Error loading data: {e}")
        return None

def create_2d_plot(df):
    """Create 2D scatter plot"""
    fig = go.Figure()
    
    if len(df) > 0:
        fig.add_trace(go.Scatter(
            x=df['x'],
            y=df['y'],
            mode='markers',
            marker=dict(
                size=12,
                color='red'
            ),
            name='Current Position'
        ))
    
    fig.update_layout(
        title='2D Position Tracking',
        xaxis_title='X (meters)',
        yaxis_title='Y (meters)',
        hovermode='closest',
        height=500,
        showlegend=True
    )
    
    return fig

def create_3d_plot(df):
    """Create 3D scatter plot"""
    fig = go.Figure(data=[go.Scatter3d(
        x=df['x'],
        y=df['y'],
        z=df['z'],
        mode='markers',
        marker=dict(
            size=6,
            color='red'
        )
    )])
    
    fig.update_layout(
        title='3D Position Tracking',
        scene=dict(
            xaxis_title='X (meters)',
            yaxis_title='Y (meters)',
            zaxis_title='Z (meters)',
            camera=dict(
                eye=dict(x=1.5, y=1.5, z=1.3)
            )
        ),
        height=600
    )
    
    return fig

def main():
    """Main application"""
    st.title("🎯 Indoor Position Tracking System")
    st.markdown("ESP8266 + Python | Real-time WiFi RSSI-based positioning")

    # Drain queued MQTT messages into session state
    msg_queue = get_msg_queue()
    while True:
        try:
            data = msg_queue.get_nowait()
        except queue.Empty:
            break
        st.session_state.messages.append({
            'timestamp': datetime.now(),
            'data': data
        })
        if len(st.session_state.messages) > 200:
            st.session_state.messages = st.session_state.messages[-200:]
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        st.subheader("MQTT Connection")
        mqtt_broker = st.text_input("Broker Address", "localhost")
        
        if st.button("🔗 Connect to MQTT"):
            with st.spinner("Connecting..."):
                start_mqtt_client(mqtt_broker)

        mqtt_client = start_mqtt_client(mqtt_broker)
        
        # Connection status
        if mqtt_client and mqtt_client.is_connected():
            st.success("✅ MQTT Connected")
        else:
            st.info("⏳ Connecting to MQTT...")
        
        st.divider()
        st.subheader("Current Position")
        
        # Extract latest position from messages
        if st.session_state.messages:
            latest = st.session_state.messages[-1]['data']
            pos = latest.get('position', {})
            scanner_id = latest.get('scanner_id', 'unknown')
            st.caption(f"Tracking device: {scanner_id}")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("X", f"{pos.get('x', 0):.2f} m")
            with col2:
                st.metric("Y", f"{pos.get('y', 0):.2f} m")
            with col3:
                st.metric("Z", f"{pos.get('z', 0):.2f} m")
        else:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("X", "0.00 m")
            with col2:
                st.metric("Y", "0.00 m")
            with col3:
                st.metric("Z", "0.00 m")
        
        st.divider()
        st.subheader("📊 Statistics")
        st.metric("Messages received", len(st.session_state.messages))
    
    # Main content
    if st.session_state.messages:
        # Use only the latest position for display
        latest_msg = st.session_state.messages[-1]
        latest_pos = latest_msg['data'].get('position', {})
        df = pd.DataFrame([
            {
                'timestamp': latest_msg['timestamp'],
                'x': latest_pos.get('x', 0),
                'y': latest_pos.get('y', 0),
                'z': latest_pos.get('z', 0),
                'scanner_id': latest_msg['data'].get('scanner_id', 'unknown')
            }
        ])
        
        # Tabs
        tab1, tab2, tab3, tab4 = st.tabs(["📊 Real-time 2D", "🎲 3D View", "📈 Charts", "📋 Data"])
        
        with tab1:
            st.subheader("Real-time 2D Position")
            st.plotly_chart(create_2d_plot(df), use_container_width=True)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("X", f"{df['x'].iloc[0]:.2f}m")
            with col2:
                st.metric("Y", f"{df['y'].iloc[0]:.2f}m")
            with col3:
                st.metric("Z", f"{df['z'].iloc[0]:.2f}m")
        
        with tab2:
            st.subheader("3D Position View")
            st.plotly_chart(create_3d_plot(df), use_container_width=True)
        
        with tab3:
            st.subheader("Position (Current)")
            st.table(df[['x', 'y', 'z', 'scanner_id']])
        
        with tab4:
            st.subheader("Raw Data")
            st.dataframe(df, use_container_width=True)
            
            csv = df.to_csv(index=False)
            st.download_button(
                label="📥 Download CSV",
                data=csv,
                file_name=f"position_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
    else:
        st.info("⏳ Waiting for position data...")
        st.info("Make sure:\n1. Server is running (python server/main.py)\n2. Simulator is running (python server/simulate_esp32.py)\n3. MQTT is connected")
    
    # Auto-refresh every 2 seconds
    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        if st.checkbox("Auto-refresh (2s)", value=True):
            time.sleep(2)
            st.rerun()

if __name__ == "__main__":
    # Start MQTT client on app load
    start_mqtt_client()
    main()
