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

@st.cache_data
def load_beacons():
    """Load beacon positions for plotting"""
    try:
        config_path = Path(__file__).resolve().parents[1] / "config" / "beacons.json"
        with open(config_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data.get("beacons", [])
    except Exception as e:
        print(f"Error loading beacons: {e}")
        return []

def load_settings():
    """Load RSSI settings"""
    try:
        config_path = Path(__file__).resolve().parents[1] / "config" / "settings.json"
        with open(config_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data
    except Exception as e:
        print(f"Error loading settings: {e}")
        return {}

def save_beacons(beacons):
    """Save beacon positions"""
    try:
        config_path = Path(__file__).resolve().parents[1] / "config" / "beacons.json"
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump({"beacons": beacons}, f, indent=2)
        st.cache_data.clear()
        return True
    except Exception as e:
        print(f"Error saving beacons: {e}")
        return False

def save_settings(settings):
    """Save RSSI settings"""
    try:
        config_path = Path(__file__).resolve().parents[1] / "config" / "settings.json"
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(settings, f, indent=2)
        return True
    except Exception as e:
        print(f"Error saving settings: {e}")
        return False

def compute_bounds(beacons, padding=1.0):
    if not beacons:
        return (-1, 11, -1, 11)
    xs = [b["position"]["x"] for b in beacons]
    ys = [b["position"]["y"] for b in beacons]
    min_x, max_x = min(xs) - padding, max(xs) + padding
    min_y, max_y = min(ys) - padding, max(ys) + padding
    return (min_x, max_x, min_y, max_y)

def create_2d_plot(df, beacons, show_history=False):
    """Create 2D scatter plot"""
    fig = go.Figure()
    
    if beacons:
        beacon_x = [b["position"]["x"] for b in beacons]
        beacon_y = [b["position"]["y"] for b in beacons]
        beacon_labels = [b.get("name", b.get("address", "Beacon")) for b in beacons]
        fig.add_trace(go.Scatter(
            x=beacon_x,
            y=beacon_y,
            mode='markers+text',
            marker=dict(size=10, color='blue', symbol='square'),
            text=beacon_labels,
            textposition='top center',
            name='Beacons'
        ))

    if len(df) > 0:
        fig.add_trace(go.Scatter(
            x=df['x'],
            y=df['y'],
            mode='markers+lines' if show_history else 'markers',
            marker=dict(
                size=8 if show_history else 18,
                color='red',
                line=dict(color='black', width=1 if not show_history else 0)
            ),
            line=dict(color='darkred', width=2) if show_history else None,
            name='Current Position'
        ))

    min_x, max_x, min_y, max_y = compute_bounds(beacons)
    grid_shapes = []
    step = 1.0
    x_val = min_x
    while x_val <= max_x:
        grid_shapes.append(dict(
            type='line', x0=x_val, x1=x_val, y0=min_y, y1=max_y,
            line=dict(color='lightgray', width=1)
        ))
        x_val += step
    y_val = min_y
    while y_val <= max_y:
        grid_shapes.append(dict(
            type='line', x0=min_x, x1=max_x, y0=y_val, y1=y_val,
            line=dict(color='lightgray', width=1)
        ))
        y_val += step
    
    fig.update_layout(
        title='2D Position Tracking (Current)',
        xaxis_title='X (meters)',
        yaxis_title='Y (meters)',
        hovermode='closest',
        height=520,
        showlegend=True,
        shapes=grid_shapes,
        xaxis=dict(range=[min_x, max_x], zeroline=True, zerolinewidth=1, zerolinecolor='gray'),
        yaxis=dict(range=[min_y, max_y], zeroline=True, zerolinewidth=1, zerolinecolor='gray')
    )
    
    return fig

def create_3d_plot(df, beacons, show_history=False):
    """Create 3D scatter plot"""
    fig = go.Figure()

    min_x, max_x, min_y, max_y = compute_bounds(beacons, padding=0.5)
    room_height = 2.8
    if beacons:
        room_height = max(b["position"]["z"] for b in beacons) + 0.5

    # Room floor
    fig.add_trace(go.Mesh3d(
        x=[min_x, max_x, max_x, min_x],
        y=[min_y, min_y, max_y, max_y],
        z=[0, 0, 0, 0],
        i=[0, 0],
        j=[1, 2],
        k=[2, 3],
        color='rgba(210, 220, 235, 0.65)',
        name='Floor',
        hoverinfo='skip'
    ))

    # Room walls (semi-transparent)
    wall_color = 'rgba(190, 200, 215, 0.25)'
    fig.add_trace(go.Mesh3d(
        x=[min_x, min_x, min_x, min_x],
        y=[min_y, max_y, max_y, min_y],
        z=[0, 0, room_height, room_height],
        i=[0, 0], j=[1, 2], k=[2, 3],
        color=wall_color, name='Wall', hoverinfo='skip'
    ))
    fig.add_trace(go.Mesh3d(
        x=[max_x, max_x, max_x, max_x],
        y=[min_y, max_y, max_y, min_y],
        z=[0, 0, room_height, room_height],
        i=[0, 0], j=[1, 2], k=[2, 3],
        color=wall_color, name='Wall', hoverinfo='skip'
    ))
    fig.add_trace(go.Mesh3d(
        x=[min_x, max_x, max_x, min_x],
        y=[min_y, min_y, min_y, min_y],
        z=[0, 0, room_height, room_height],
        i=[0, 0], j=[1, 2], k=[2, 3],
        color=wall_color, name='Wall', hoverinfo='skip'
    ))
    fig.add_trace(go.Mesh3d(
        x=[min_x, max_x, max_x, min_x],
        y=[max_y, max_y, max_y, max_y],
        z=[0, 0, room_height, room_height],
        i=[0, 0], j=[1, 2], k=[2, 3],
        color=wall_color, name='Wall', hoverinfo='skip'
    ))

    if beacons:
        beacon_x = [b["position"]["x"] for b in beacons]
        beacon_y = [b["position"]["y"] for b in beacons]
        beacon_z = [b["position"]["z"] for b in beacons]
        beacon_labels = [b.get("name", b.get("address", "Beacon")) for b in beacons]
        fig.add_trace(go.Scatter3d(
            x=beacon_x,
            y=beacon_y,
            z=beacon_z,
            mode='markers+text',
            marker=dict(size=6, color='blue'),
            text=beacon_labels,
            textposition='top center',
            name='Beacons'
        ))

    fig.add_trace(go.Scatter3d(
        x=df['x'],
        y=df['y'],
        z=df['z'],
        mode='markers+lines+text' if show_history else 'markers+text',
        marker=dict(
            size=4 if show_history else 10,
            color='red',
            line=dict(color='black', width=1 if not show_history else 0)
        ),
        line=dict(color='darkred', width=2) if show_history else None,
        text=["Device1"] * len(df),
        textposition='top center',
        name='Current Position'
    ))
    
    fig.update_layout(
        title='3D Position Tracking (Current)',
        scene=dict(
            xaxis_title='X (meters)',
            yaxis_title='Y (meters)',
            zaxis_title='Z (meters)',
            xaxis=dict(range=[min_x, max_x], zeroline=True, zerolinewidth=1, zerolinecolor='gray'),
            yaxis=dict(range=[min_y, max_y], zeroline=True, zerolinewidth=1, zerolinecolor='gray'),
            zaxis=dict(range=[0, room_height], zeroline=True, zerolinewidth=1, zerolinecolor='gray'),
            camera=dict(
                eye=dict(x=1.6, y=1.6, z=1.2)
            )
        ),
        height=650,
        showlegend=True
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
        st.subheader("🔧 RSSI Calibration")
        
        with st.expander("Calibrate RSSI Model"):
            st.write("**Instructions:**")
            st.write("1. Place device at known distance from beacon")
            st.write("2. Record RSSI value and distance")
            st.write("3. Repeat at 1m, 2m, 3m distances")
            
            if 'calibration_data' not in st.session_state:
                st.session_state.calibration_data = {}
            
            col1, col2 = st.columns(2)
            with col1:
                cal_distance = st.number_input("Distance (m)", value=1.0, min_value=0.1, max_value=50.0, step=0.1, key="cal_dist")
            with col2:
                cal_rssi = st.number_input("RSSI (dBm)", value=-40, min_value=-100, max_value=0, step=1, key="cal_rssi")
            
            if st.button("📝 Record Measurement", key="record_cal"):
                key = f"{cal_distance:.1f}m"
                if key not in st.session_state.calibration_data:
                    st.session_state.calibration_data[key] = []
                st.session_state.calibration_data[key].append(cal_rssi)
                st.success(f"✅ Recorded: {cal_distance:.1f}m = {cal_rssi} dBm")
            
            if st.session_state.calibration_data:
                st.write("**Measurements:**")
                for distance, rssi_values in sorted(st.session_state.calibration_data.items()):
                    avg_rssi = sum(rssi_values) / len(rssi_values)
                    st.write(f"  {distance}: {len(rssi_values)} readings, avg={avg_rssi:.1f} dBm")
        
        st.divider()
        st.subheader("📍 Beacon Positions")
        
        with st.expander("Adjust Beacon Positions"):
            beacons = load_beacons()
            updated_beacons = []
            
            for i, beacon in enumerate(beacons):
                st.write(f"**{beacon.get('name', f'Beacon {i+1}')}**")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    x = st.number_input(f"X (m)", 
                                       value=beacon["position"]["x"], 
                                       step=0.1, key=f"bx{i}")
                with col2:
                    y = st.number_input(f"Y (m)", 
                                       value=beacon["position"]["y"], 
                                       step=0.1, key=f"by{i}")
                with col3:
                    z = st.number_input(f"Z (m)", 
                                       value=beacon["position"]["z"], 
                                       step=0.1, key=f"bz{i}")
                
                beacon["position"] = {"x": x, "y": y, "z": z}
                updated_beacons.append(beacon)
                st.divider()
            
            if st.button("💾 Save Beacon Positions"):
                if save_beacons(updated_beacons):
                    st.success("✅ Beacon positions updated!")
                else:
                    st.error("❌ Failed to save")
        
        st.divider()
        st.subheader("Current Position")
        
        # Extract latest position from messages
        if st.session_state.messages:
            latest = st.session_state.messages[-1]['data']
            pos = latest.get('position', {})
            scanner_id = latest.get('scanner_id', 'unknown')
            st.caption(f"Tracking: {scanner_id}")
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
        beacons = load_beacons()
        # Build history dataframe
        history_rows = []
        for msg in st.session_state.messages:
            pos = msg['data'].get('position', {})
            history_rows.append({
                'timestamp': msg['timestamp'],
                'x': pos.get('x', 0),
                'y': pos.get('y', 0),
                'z': pos.get('z', 0),
                'scanner_id': msg['data'].get('scanner_id', 'unknown')
            })
        df_history = pd.DataFrame(history_rows)

        # Use only the latest position for display
        latest_msg = st.session_state.messages[-1]
        latest_pos = latest_msg['data'].get('position', {})
        latest_scanner = latest_msg['data'].get('scanner_id', 'unknown')
        df = pd.DataFrame([
            {
                'timestamp': latest_msg['timestamp'],
                'x': latest_pos.get('x', 0),
                'y': latest_pos.get('y', 0),
                'z': latest_pos.get('z', 0),
                'scanner_id': latest_msg['data'].get('scanner_id', 'unknown')
            }
        ])

        st.subheader("Current Location")
        col1, col2, col3, col4 = st.columns([1.2, 1, 1, 1])
        with col1:
            st.metric("Device", latest_scanner)
            st.caption("Red dot = device position. Blue squares = beacon locations. Grid lines are 1 meter.")
        with col2:
            st.metric("X (m)", f"{df['x'].iloc[0]:.2f}")
        with col3:
            st.metric("Y (m)", f"{df['y'].iloc[0]:.2f}")
        with col4:
            st.metric("Z (m)", f"{df['z'].iloc[0]:.2f}")

        view_mode = st.radio(
            "View mode",
            ["Current only", "History"],
            horizontal=True
        )
        show_history = view_mode == "History"
        if show_history:
            history_limit = st.selectbox(
                "History points",
                [5, 10, 20, 50, 100, 200],
                index=0
            )
            df_view = df_history.tail(history_limit)
        else:
            df_view = df
        
        # Tabs
        tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Real-time 2D", "🎲 3D View", "📈 Charts", "🔍 Diagnostics", "📋 Data"])
        
        with tab1:
            st.subheader("Real-time 2D Position")
            st.plotly_chart(create_2d_plot(df_view, beacons, show_history), use_container_width=True)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("X", f"{df_view['x'].iloc[-1]:.2f}m")
            with col2:
                st.metric("Y", f"{df_view['y'].iloc[-1]:.2f}m")
            with col3:
                st.metric("Z", f"{df_view['z'].iloc[-1]:.2f}m")
        
        with tab2:
            st.subheader("3D Position View")
            st.caption("Room view: blue squares = beacons, red dot = device, light walls/floor = room bounds.")
            st.plotly_chart(create_3d_plot(df_view, beacons, show_history), use_container_width=True)
        
        with tab3:
            st.subheader("Position (Current)" if not show_history else "Position (History)")
            st.table(df_view[['x', 'y', 'z', 'scanner_id']])
        
        with tab4:
            st.subheader("🔍 Positioning Diagnostics")
            st.write("**Current RSSI Settings:**")
            settings = load_settings()
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Reference RSSI", f"{settings.get('rssi_reference', 'N/A')} dBm")
            with col2:
                st.metric("Path Loss Exp", f"{settings.get('path_loss_exponent', 'N/A')}")
            with col3:
                st.metric("Messages", len(st.session_state.messages))
            
            st.divider()
            
            # Calculate distances from beacons
            if not df_view.empty and beacons:
                latest_pos = df_view.iloc[-1]
                device_x, device_y, device_z = latest_pos['x'], latest_pos['y'], latest_pos['z']
                
                st.write("**Distance from Device to Beacons:**")
                dist_cols = st.columns(len(beacons))
                
                for i, beacon in enumerate(beacons):
                    beacon_name = beacon.get('name', f'Beacon {i+1}')
                    bx, by, bz = beacon['position']['x'], beacon['position']['y'], beacon['position']['z']
                    calc_dist = ((device_x - bx)**2 + (device_y - by)**2 + (device_z - bz)**2)**0.5
                    
                    with dist_cols[i]:
                        st.metric(beacon_name, f"{calc_dist:.2f} m")
                
                st.divider()
                st.write("**Beacon Triangle Information:**")
                
                # Check if inside triangle
                def point_in_triangle(p, a, b, c):
                    def sign(p1, p2, p3):
                        return (p1[0] - p3[0]) * (p2[1] - p3[1]) - (p2[0] - p3[0]) * (p1[1] - p3[1])
                    d1 = sign(p, a, b)
                    d2 = sign(p, b, c)
                    d3 = sign(p, c, a)
                    has_neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
                    has_pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
                    return not (has_neg and has_pos)
                
                if len(beacons) >= 3:
                    b1, b2, b3 = beacons[0]['position'], beacons[1]['position'], beacons[2]['position']
                    inside = point_in_triangle(
                        (device_x, device_y),
                        (b1['x'], b1['y']),
                        (b2['x'], b2['y']),
                        (b3['x'], b3['y'])
                    )
                    
                    if inside:
                        st.success("✅ Position is INSIDE beacon triangle")
                    else:
                        st.warning("⚠️ Position is OUTSIDE beacon triangle - check calibration!")
            else:
                st.info("⏳ Waiting for position data...")
        
        with tab5:
            st.subheader("Raw Data")
            st.dataframe(df_view, use_container_width=True)
            
            csv = df_view.to_csv(index=False)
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
