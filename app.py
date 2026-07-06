import streamlit as st

st.set_page_config(
    page_title="🌱 Plant Monitor",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main {
        background: linear-gradient(135deg, #134e4a 0%, #064e3b 100%);
    }
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #064e3b 100%);
    }
    h1, h2, h3 { color: #4ade80 !important; }
    .metric-card {
        background: rgba(255,255,255,0.05);
        padding: 1.5rem;
        border-radius: 1rem;
        border: 1px solid rgba(74,222,128,0.2);
    }
    [data-testid="stSidebar"] {
        background: rgba(0,0,0,0.3);
    }
</style>
""", unsafe_allow_html=True)

# Initialize database on startup
from utils.database import init_db
init_db()

st.title("🌱 IoT Plant Monitoring System")
st.markdown("### Welcome to your Smart Garden Dashboard")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="metric-card">
    <h3>📊 Dashboard</h3>
    <p>Monitor real-time sensor data:</p>
    <ul>
        <li>🌡️ Temperature</li>
        <li>💧 Humidity</li>
        <li>🌱 Soil Moisture</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="metric-card">
    <h3>📷 Live Camera</h3>
    <p>ESP32-CAM features:</p>
    <ul>
        <li>🎥 Live streaming</li>
        <li>🔍 Plant segmentation</li>
        <li>🧠 Disease classification</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="metric-card">
    <h3>💬 AI Chatbot</h3>
    <p>Get expert plant advice:</p>
    <ul>
        <li>🤖 Disease diagnosis</li>
        <li>📸 Image analysis</li>
        <li>🌿 Care suggestions</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")
st.info("👈 Navigate using the sidebar to access different features!")

# System status
with st.sidebar:
    st.header("🔧 System Status")
    
    from utils.database import get_latest_sensor_data
    latest = get_latest_sensor_data(1)
    
    if latest:
        st.success("✅ Sensors Online")
        st.metric("Last Update", latest[0].get('timestamp', 'N/A')[:19])
    else:
        st.warning("⚠️ No sensor data")
    
    st.markdown("---")
    st.markdown("### 📡 Connection Info")
    st.code("API: http://localhost:8000\nApp: http://localhost:8501")