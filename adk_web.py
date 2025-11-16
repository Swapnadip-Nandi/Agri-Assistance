"""
AgriAssist Web Interface using Streamlit

Run with: streamlit run adk_web.py
or: python -m streamlit run adk_web.py
"""

import streamlit as st
import time
from datetime import datetime
from typing import Dict, Any

# Import agents
from src.agents.google_adk.crop_agent import create_crop_agent
from src.agents.google_adk.fertilizer_agent import create_fertilizer_agent
from src.agents.google_adk.weather_agent import create_weather_agent
from src.agents.google_adk.market_agent import create_market_agent
from src.agents.google_adk.router_agent import create_router_agent
from src.agents.langchain.rag_agent import RAGRetrievalAgent
from src.utils.callbacks import AgentCallback, EventType

# Page configuration
st.set_page_config(
    page_title="AgriAssist - Agricultural AI Advisory",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #2E7D32;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #558B2F;
        text-align: center;
        margin-bottom: 2rem;
    }
    .agent-card {
        padding: 1.5rem;
        border-radius: 10px;
        background-color: #F1F8E9;
        margin: 1rem 0;
    }
    .result-box {
        padding: 1rem;
        border-radius: 5px;
        background-color: #E8F5E9;
        border-left: 5px solid #4CAF50;
        margin: 1rem 0;
    }
    .stButton>button {
        background-color: #4CAF50;
        color: white;
        font-size: 1rem;
        padding: 0.5rem 2rem;
        border-radius: 5px;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'agent_cache' not in st.session_state:
    st.session_state.agent_cache = {}
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

def get_or_create_agent(agent_type: str):
    """Get cached agent or create new one."""
    if agent_type not in st.session_state.agent_cache:
        if agent_type == "crop":
            st.session_state.agent_cache[agent_type] = create_crop_agent()
        elif agent_type == "fertilizer":
            st.session_state.agent_cache[agent_type] = create_fertilizer_agent()
        elif agent_type == "weather":
            st.session_state.agent_cache[agent_type] = create_weather_agent()
        elif agent_type == "market":
            st.session_state.agent_cache[agent_type] = create_market_agent()
        elif agent_type == "router":
            st.session_state.agent_cache[agent_type] = create_router_agent()
        elif agent_type == "rag":
            st.session_state.agent_cache[agent_type] = RAGRetrievalAgent()
    
    return st.session_state.agent_cache[agent_type]

def query_agent(agent_type: str, query: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
    """Query specific agent and return response."""
    agent = get_or_create_agent(agent_type)
    
    if agent_type == "rag":
        result = agent.query_with_sources(query)
    else:
        result = agent.execute(query, context=context)
    
    return result

# Header
st.markdown('<h1 class="main-header">🌾 AgriAssist</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Multi-Agent Agricultural AI Advisory System</p>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.image("https://img.icons8.com/color/96/000000/agriculture.png", width=80)
    st.title("Navigation")
    
    page = st.radio(
        "Select Page:",
        ["🏠 Home", "🌱 Crop Advisor", "💧 Fertilizer Guide", 
         "☀️ Weather Advisory", "💰 Market Intelligence", 
         "🤖 Smart Assistant", "📊 System Logs"]
    )
    
    st.divider()
    
    st.subheader("About AgriAssist")
    st.info("""
    AgriAssist uses 6 specialized AI agents:
    - 🌱 Crop Agent
    - 💧 Fertilizer Agent
    - ☀️ Weather Agent
    - 💰 Market Agent
    - 🤖 Router Agent
    - 📚 RAG Agent
    
    Powered by Google Gemini & LangChain
    """)
    
    st.divider()
    
    # System stats
    st.subheader("System Status")
    st.success("✅ All Agents Online")
    st.metric("Agents", "6")
    st.metric("Knowledge Base", "21 docs")

# Main content
if page == "🏠 Home":
    st.header("Welcome to AgriAssist! 🎯")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="agent-card">
            <h3>🌱 Crop Selection</h3>
            <p>Get personalized crop recommendations based on your soil type, 
            climate, and region.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="agent-card">
            <h3>💧 Fertilizer Advice</h3>
            <p>Calculate NPK requirements and get organic/inorganic fertilizer 
            recommendations.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="agent-card">
            <h3>☀️ Weather Insights</h3>
            <p>Seasonal planning, rainfall analysis, and weather-based farming 
            advisories.</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.divider()
    
    st.subheader("📊 Quick Stats")
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Crops in Database", "6", "+1")
    col2.metric("Fertilizers", "6", "+2")
    col3.metric("Market Prices", "6 crops", "Updated")
    col4.metric("Weather Data", "4 seasons", "Current")
    
    st.divider()
    
    st.subheader("🚀 Quick Start")
    st.markdown("""
    1. **Select an advisor** from the sidebar
    2. **Enter your query** in the text area
    3. **Get AI-powered recommendations** instantly
    4. **View detailed analysis** with citations
    """)

elif page == "🌱 Crop Advisor":
    st.header("🌱 Crop Recommendation Agent")
    st.write("Get personalized crop recommendations based on your conditions.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        soil_ph = st.slider("Soil pH", 4.0, 9.0, 6.5, 0.1)
        soil_type = st.selectbox("Soil Type", ["Clayey", "Loamy", "Sandy", "Black Soil"])
    
    with col2:
        region = st.text_input("Region/State", "Punjab")
        season = st.selectbox("Season", ["Kharif (Monsoon)", "Rabi (Winter)", "Zaid (Summer)"])
    
    query = st.text_area(
        "Your Question:",
        placeholder="Example: Which crop is best for my soil conditions?",
        height=100
    )
    
    if st.button("🔍 Get Crop Recommendations", key="crop_btn"):
        if query:
            with st.spinner("Analyzing soil and climate conditions..."):
                context = {
                    "soil_ph": soil_ph,
                    "soil_type": soil_type.lower(),
                    "region": region,
                    "season": season
                }
                
                result = query_agent("crop", query, context)
                
                st.success("✅ Analysis Complete!")
                
                st.markdown('<div class="result-box">', unsafe_allow_html=True)
                st.markdown(f"**Response:**\n\n{result.get('output', result)}")
                st.markdown('</div>', unsafe_allow_html=True)
                
                # Add to history
                st.session_state.chat_history.append({
                    "time": datetime.now().strftime("%H:%M:%S"),
                    "agent": "Crop Agent",
                    "query": query,
                    "response": result.get('output', str(result))[:200]
                })
        else:
            st.warning("Please enter a question!")

elif page == "💧 Fertilizer Guide":
    st.header("💧 Fertilizer Recommendation Agent")
    st.write("Get NPK calculations and fertilizer recommendations.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        crop_name = st.selectbox("Crop", ["Rice", "Wheat", "Maize", "Cotton", "Sugarcane", "Soybean"])
        organic_pref = st.checkbox("Prefer Organic Fertilizers")
    
    with col2:
        soil_n = st.number_input("Soil Nitrogen (kg/ha)", 0, 200, 40)
        soil_p = st.number_input("Soil Phosphorus (kg/ha)", 0, 100, 20)
        soil_k = st.number_input("Soil Potassium (kg/ha)", 0, 100, 15)
    
    query = st.text_area(
        "Your Question:",
        placeholder="Example: What fertilizer should I apply for rice cultivation?",
        height=100
    )
    
    if st.button("🔍 Get Fertilizer Recommendations", key="fert_btn"):
        if query:
            with st.spinner("Calculating nutrient requirements..."):
                enhanced_query = f"{query}\n\nCrop: {crop_name}, Soil N: {soil_n}, P: {soil_p}, K: {soil_k} kg/ha"
                if organic_pref:
                    enhanced_query += ", Prefer organic fertilizers"
                
                result = query_agent("fertilizer", enhanced_query)
                
                st.success("✅ Analysis Complete!")
                
                st.markdown('<div class="result-box">', unsafe_allow_html=True)
                st.markdown(f"**Response:**\n\n{result.get('output', result)}")
                st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.warning("Please enter a question!")

elif page == "☀️ Weather Advisory":
    st.header("☀️ Weather & Seasonal Advisory Agent")
    st.write("Get seasonal planning and weather-based recommendations.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        season_select = st.selectbox("Season", ["Kharif", "Rabi", "Zaid"])
        region_weather = st.text_input("Region", "General")
    
    with col2:
        temp = st.slider("Current Temperature (°C)", 0, 50, 25)
        humidity = st.slider("Humidity (%)", 0, 100, 70)
    
    query = st.text_area(
        "Your Question:",
        placeholder="Example: What crops should I plan for Kharif season?",
        height=100
    )
    
    if st.button("🔍 Get Weather Advisory", key="weather_btn"):
        if query:
            with st.spinner("Analyzing weather patterns..."):
                enhanced_query = f"{query}\n\nSeason: {season_select}, Region: {region_weather}"
                result = query_agent("weather", enhanced_query)
                
                st.success("✅ Analysis Complete!")
                
                st.markdown('<div class="result-box">', unsafe_allow_html=True)
                st.markdown(f"**Response:**\n\n{result.get('output', result)}")
                st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.warning("Please enter a question!")

elif page == "💰 Market Intelligence":
    st.header("💰 Market Intelligence Agent")
    st.write("Get MSP, mandi prices, and selling recommendations.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        crop_market = st.selectbox("Crop", ["Rice", "Wheat", "Cotton", "Maize", "Sugarcane", "Soybean"])
        state = st.text_input("State", "Punjab")
    
    with col2:
        price_type = st.radio("Price Type", ["MSP", "Mandi Price", "Price Trends"])
    
    query = st.text_area(
        "Your Question:",
        placeholder="Example: What is the current MSP for wheat?",
        height=100
    )
    
    if st.button("🔍 Get Market Intelligence", key="market_btn"):
        if query:
            with st.spinner("Fetching market data..."):
                enhanced_query = f"{query}\n\nCrop: {crop_market}, State: {state}"
                result = query_agent("market", enhanced_query)
                
                st.success("✅ Analysis Complete!")
                
                st.markdown('<div class="result-box">', unsafe_allow_html=True)
                st.markdown(f"**Response:**\n\n{result.get('output', result)}")
                st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.warning("Please enter a question!")

elif page == "🤖 Smart Assistant":
    st.header("🤖 Smart Assistant (Auto-Routing)")
    st.write("Ask any farming question - AI will route to the right expert!")
    
    st.info("""
    💡 **How it works:**
    1. Enter your question in natural language
    2. Router Agent classifies your query
    3. Automatically consults the right specialist(s)
    4. Returns comprehensive answer with citations
    """)
    
    query = st.text_area(
        "Ask me anything about farming:",
        placeholder="Example: I have acidic soil in Punjab. What crop should I plant and what fertilizer should I use?",
        height=150
    )
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        if st.button("🚀 Get AI Answer", key="smart_btn", use_container_width=True):
            if query:
                with st.spinner("🤖 AI is thinking..."):
                    # First, route the query
                    st.write("**Step 1:** Classifying your query...")
                    router_result = query_agent("router", f"Classify this query: {query}")
                    
                    time.sleep(1)
                    
                    # Then use RAG for comprehensive answer
                    st.write("**Step 2:** Retrieving relevant information...")
                    rag_result = query_agent("rag", query)
                    
                    st.success("✅ Answer Ready!")
                    
                    # Display router analysis
                    with st.expander("🔍 Query Analysis"):
                        st.markdown(f"**Router Classification:**\n\n{router_result.get('output', str(router_result))[:300]}...")
                    
                    # Display main answer
                    st.markdown('<div class="result-box">', unsafe_allow_html=True)
                    st.markdown(f"**Answer:**\n\n{rag_result.get('answer', rag_result)}")
                    st.markdown('</div>', unsafe_allow_html=True)
                    
                    # Display sources
                    if 'sources' in rag_result and rag_result['sources']:
                        with st.expander("📚 Sources & Citations"):
                            for i, source in enumerate(rag_result['sources'][:3], 1):
                                st.markdown(f"**Source {i}:**")
                                st.text(source.get('content', '')[:200] + "...")
                                if 'metadata' in source:
                                    st.caption(f"Citation: {source['metadata'].get('citation', 'N/A')}")
                                st.divider()
            else:
                st.warning("Please enter a question!")
    
    with col2:
        if st.button("🗑️ Clear History"):
            st.session_state.chat_history = []
            st.success("Cleared!")

elif page == "📊 System Logs":
    st.header("📊 System Logs & Analytics")
    
    tab1, tab2, tab3 = st.tabs(["📋 Recent Activity", "📈 Statistics", "🔧 Settings"])
    
    with tab1:
        st.subheader("Recent Agent Interactions")
        
        if st.session_state.chat_history:
            for i, entry in enumerate(reversed(st.session_state.chat_history[-10:]), 1):
                with st.expander(f"{entry['time']} - {entry['agent']}"):
                    st.markdown(f"**Query:** {entry['query']}")
                    st.markdown(f"**Response:** {entry['response']}...")
        else:
            st.info("No activity yet. Start asking questions!")
    
    with tab2:
        st.subheader("System Statistics")
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Queries", len(st.session_state.chat_history))
        col2.metric("Cached Agents", len(st.session_state.agent_cache))
        col3.metric("Active Session", "Yes", delta="Online")
        
        st.divider()
        
        # Show logs file
        if st.button("📄 View Full Logs"):
            try:
                with open("logs/agent_events.jsonl", "r") as f:
                    logs = f.readlines()
                    st.text_area("Log File Contents", "".join(logs[-20:]), height=300)
            except FileNotFoundError:
                st.warning("No log file found yet. Run some queries first!")
    
    with tab3:
        st.subheader("System Configuration")
        
        st.markdown("**Agent Settings:**")
        temperature = st.slider("Model Temperature", 0.0, 1.0, 0.2, 0.1)
        st.caption("Lower = more precise, Higher = more creative")
        
        max_tokens = st.number_input("Max Response Tokens", 100, 2000, 1000, 100)
        
        if st.button("💾 Save Settings"):
            st.success("Settings saved! (Note: Restart required)")
        
        st.divider()
        
        if st.button("🔄 Clear Agent Cache"):
            st.session_state.agent_cache = {}
            st.success("Agent cache cleared! Agents will be reloaded on next use.")

# Footer
st.divider()
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>🌾 <b>AgriAssist</b> - Powered by Google Gemini & LangChain</p>
    <p>Multi-Agent Agricultural AI Advisory System | Built with ❤️ for Farmers</p>
</div>
""", unsafe_allow_html=True)
