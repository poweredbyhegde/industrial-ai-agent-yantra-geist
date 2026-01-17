import streamlit as st
import boto3
import json
import pandas as pd
from datetime import datetime

# --- 1. APP CONFIGURATION ---
LAMBDA_FUNCTION_NAME = "VirtualTechnicianBrain"
REGION = "us-east-1" 

# Initialize AWS Client
lambda_client = boto3.client("lambda", region_name=REGION)

st.set_page_config(
    page_title="Industrial Guardian AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 2. CUSTOM CSS (THE "APP" LOOK) ---
st.markdown("""
    <style>
    /* Main Background - Dark Industrial Gradient */
    .stApp {
        background: linear-gradient(to bottom right, #0f172a, #1e293b);
        color: #e2e8f0;
    }
    
    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #020617;
        border-right: 1px solid #1e293b;
    }
    
    /* Custom Card Containers */
    .css-card {
        background-color: #1e293b;
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 20px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        margin-bottom: 20px;
    }
    
    /* Metric styling */
    div[data-testid="stMetric"] {
        background-color: #0f172a;
        border: 1px solid #334155;
        padding: 15px;
        border-radius: 8px;
        transition: transform 0.2s;
    }
    div[data-testid="stMetric"]:hover {
        transform: scale(1.02);
        border-color: #3b82f6;
    }
    
    /* Button Styling */
    .stButton > button {
        background: linear-gradient(45deg, #2563eb, #3b82f6);
        color: white;
        border: none;
        padding: 0.5rem 1rem;
        border-radius: 8px;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        background: linear-gradient(45deg, #1d4ed8, #2563eb);
        box-shadow: 0 0 15px rgba(59, 130, 246, 0.5);
    }

    /* Status Badges */
    .status-critical {
        background-color: #450a0a;
        color: #f87171;
        padding: 5px 10px;
        border-radius: 4px;
        border: 1px solid #7f1d1d;
        font-weight: bold;
        text-align: center;
    }
    .status-normal {
        background-color: #052e16;
        color: #4ade80;
        padding: 5px 10px;
        border-radius: 4px;
        border: 1px solid #14532d;
        font-weight: bold;
        text-align: center;
    }
    
    /* Remove default Streamlit Header */
    header[data-testid="stHeader"] {
        visibility: hidden;
    }
    </style>
    """, unsafe_allow_html=True)

# --- 3. SESSION STATE ---
if 'history' not in st.session_state:
    st.session_state.history = pd.DataFrame(columns=['timestamp', 'vibration', 'temperature'])

# --- 4. SIDEBAR CONTROLS ---
with st.sidebar:
    st.markdown("### 🎛️ Control Panel")
    
    machine_id = st.selectbox("Select Asset", ["LATHE-001", "DRILL-PRESS-09", "HYDRAULIC-PUMP-X"])
    
    with st.container(border=True):
        st.markdown("**Sensor Simulation**")
        vibration = st.slider("Vibration (Hz)", 0.0, 100.0, 45.0)
        temp = st.slider("Temperature (°C)", 20.0, 150.0, 65.0)
        rpm = st.number_input("RPM", 0, 5000, 1200)
        status_code = st.selectbox("System Status", ["OPERATIONAL", "WARNING", "ERROR"])

    st.markdown("<br>", unsafe_allow_html=True)
    analyze_btn = st.button("🚀 INITIATE DIAGNOSTICS", use_container_width=True)
    
    if st.button("🔄 Clear Buffer", use_container_width=True):
        st.session_state.history = pd.DataFrame(columns=['timestamp', 'vibration', 'temperature'])
        st.rerun()

# --- 5. MAIN DASHBOARD ---
st.markdown("## 🛡️ Industrial Guardian AI")
st.markdown("#### Autonomous Maintenance & Diagnostics System")

# Layout: 2 Columns (Left for Data, Right for Intelligence)
col_left, col_right = st.columns([1.5, 2], gap="large")

# --- LEFT COLUMN: TELEMETRY ---
with col_left:
    st.markdown("### 📡 Live Telemetry")
    
    # 3 Metrics in a row
    m1, m2, m3 = st.columns(3)
    with m1:
        st.metric("Vibration", f"{vibration} Hz", delta=f"{vibration-50:.1f}" if vibration > 50 else "Stable", delta_color="inverse")
    with m2:
        st.metric("Temp", f"{temp}°C", delta=f"{temp-80:.1f}" if temp > 80 else "Stable", delta_color="inverse")
    with m3:
        st.metric("RPM", f"{rpm}")

    # Chart Container
    with st.container(border=True):
        st.markdown("**Real-time Trend Analysis**")
        if not st.session_state.history.empty:
            chart_data = st.session_state.history.set_index('timestamp')
            st.line_chart(chart_data, height=250)
        else:
            st.info("Waiting for data stream...")

# --- RIGHT COLUMN: AI INTELLIGENCE ---
with col_right:
    st.markdown("### 🧠 Neural Diagnostic Engine")
    
    if analyze_btn:
        # Update History
        new_data = pd.DataFrame({
            'timestamp': [datetime.now().strftime("%H:%M:%S")],
            'vibration': [vibration],
            'temperature': [temp]
        })
        st.session_state.history = pd.concat([st.session_state.history, new_data], ignore_index=True)

        with st.spinner("Analyzing spectral signatures & technical manuals..."):
            try:
                # API Call
                payload = {
                    "machine_id": machine_id,
                    "vibration_hz": vibration,
                    "temperature_c": temp,
                    "rpm": rpm,
                    "status_code": status_code
                }
                
                response = lambda_client.invoke(
                    FunctionName=LAMBDA_FUNCTION_NAME,
                    InvocationType="RequestResponse",
                    Payload=json.dumps(payload)
                )
                response_payload = json.loads(response['Payload'].read().decode("utf-8"))
                
                if response_payload.get('statusCode') == 200:
                    data = response_payload['body']
                    
                    # 1. Severity Banner
                    sev = data.get('severity', 'UNKNOWN').upper()
                    if sev in ["CRITICAL", "HIGH"]:
                        st.markdown(f'<div class="status-critical">🚨 {sev} ANOMALY DETECTED</div>', unsafe_allow_html=True)
                    else:
                        st.markdown(f'<div class="status-normal">✅ SYSTEM {sev}</div>', unsafe_allow_html=True)
                    
                    st.markdown("<br>", unsafe_allow_html=True)
                    
                    # 2. Main Analysis Card
                    with st.container(border=True):
                        st.markdown(f"**📍 Root Cause Analysis:** {data.get('detected_anomaly')}")
                        st.markdown(f"**🤖 AI Technician Summary:**")
                        st.write(data.get('technician_summary'))
                    
                    # 3. Recommendations & Manuals
                    c1, c2 = st.columns(2)
                    with c1:
                        st.markdown("#### 🛠️ Action Plan")
                        for action in data.get('suggested_actions', []):
                            st.info(action)
                    
                    with c2:
                        st.markdown("#### 📚 Reference Docs")
                        for page in data.get('reference_manual_pages', []):
                            st.caption(f"📄 {page}")
                            
                else:
                    st.error(f"Diagnostic Failed. Status Code: {response_payload.get('statusCode')}")
                    # Show the raw error message from AWS so we can fix it
                    st.json(response_payload)

            except Exception as e:
                st.error(f"Connection Error: {str(e)}")
    else:
        # Placeholder State
        with st.container(border=True):
            st.markdown("""
            **System Standby**
            
            Ready to process sensor fusion data.
            1. Adjust simulation parameters on the left.
            2. Click **INITIATE DIAGNOSTICS** to run the AI model.
            """)