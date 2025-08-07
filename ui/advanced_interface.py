import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from datetime import datetime, timedelta
import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.enhanced_agents import EnhancedAgentCoordinator

class AdvancedChatInterface:
    def __init__(self):
        self.coordinator = EnhancedAgentCoordinator()
        
    def run(self):
        st.set_page_config(
            page_title="Virtual AI World - Advanced",
            page_icon="🤖",
            layout="wide",
            initial_sidebar_state="expanded"
        )
        
        # Custom CSS for better styling
        st.markdown("""
        <style>
        .main-header {
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
            padding: 1rem;
            border-radius: 10px;
            color: white;
            text-align: center;
            margin-bottom: 2rem;
        }
        .agent-card {
            background: #f8f9fa;
            padding: 1rem;
            border-radius: 8px;
            border-left: 4px solid #667eea;
            margin-bottom: 1rem;
        }
        .metric-card {
            background: white;
            padding: 1rem;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        </style>
        """, unsafe_allow_html=True)
        
        # Header
        st.markdown("""
        <div class="main-header">
            <h1>🤖 Virtual AI World - Advanced Intelligence System</h1>
            <p>Your Complete Business AI Assistant with Vector Memory & Analytics</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Main layout
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col1:
            self._render_sidebar()
        
        with col2:
            self._render_chat_interface()
            
        with col3:
            self._render_analytics_panel()
    
    def _render_sidebar(self):
        st.header("🎯 Control Panel")
        
        # Agent selection
        agent_options = ["🎯 Auto-Route"] + [f"{name.title()}" for name in self.coordinator.agents.keys()]
        selected_agent = st.selectbox("Choose Agent:", agent_options)
        
        if selected_agent != "🎯 Auto-Route":
            selected_agent = selected_agent.lower()
        else:
            selected_agent = None
        
        st.session_state.selected_agent = selected_agent
        
        # Agent status
        st.subheader("📊 Agent Status")
        for name, agent in self.coordinator.agents.items():
            stats = agent.get_stats()
            
            with st.expander(f"{stats['name']} ({stats['role']})"):
                st.metric("Messages", stats['short_term_memory_count'])
                st.metric("Knowledge", stats['long_term_memory_count']) 
                st.metric("Tools", stats['tools_count'])
                
                # Vector memory stats
                try:
                    collection = agent.vector_memory.collection
                    vector_count = collection.count()
                    st.metric("Vector Memories", vector_count)
                except:
                    st.metric("Vector Memories", "N/A")
        
        # Quick actions
        st.subheader("⚡ Quick Actions")
        
        if st.button("💾 Save All Memories"):
            for agent in self.coordinator.agents.values():
                agent.memory.save_to_disk()
            st.success("Memories saved!")
        
        if st.button("📊 Generate Business Report"):
            with st.spinner("Generating report..."):
                report = self.coordinator.generate_business_report()
                st.session_state.business_report = report
                st.success("Report generated!")
        
        if st.button("🔍 Cross-Agent Insights"):
            topic = st.text_input("Enter topic for insights:", "business performance")
            if topic:
                insights = self.coordinator.get_cross_agent_insights(topic)
                st.session_state.cross_insights = insights
    
    def _render_chat_interface(self):
        st.header("💬 Intelligent Chat Interface")
        
        # Initialize chat history
        if "messages" not in st.session_state:
            st.session_state.messages = []
        
        # Display chat history with enhanced styling
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                if message["role"] == "assistant":
                    st.markdown(f"""
                    <div class="agent-card">
                        <strong>{message.get('agent', 'Assistant')}:</strong><br>
                        {message['content']}
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Show cross-context if available
                    if message.get('cross_context'):
                        with st.expander("🔗 Related Context"):
                            st.write(message['cross_context'])
                else:
                    st.write(message["content"])
        
        # Chat input
        if prompt := st.chat_input("Ask your AI assistants anything..."):
            # Add user message
            st.session_state.messages.append({"role": "user", "content": prompt})
            
            # Display user message
            with st.chat_message("user"):
                st.write(prompt)
            
            # Get agent response
            with st.chat_message("assistant"):
                with st.spinner("🤖 Thinking..."):
                    result = self.coordinator.route_message(
                        prompt, 
                        st.session_state.get('selected_agent')
                    )
                    
                    agent_name = result["agent"]
                    response = result["response"]
                    cross_context = result.get("cross_context", "")
                    
                    # Display response with styling
                    st.markdown(f"""
                    <div class="agent-card">
                        <strong>{agent_name}:</strong><br>
                        {response}
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Show cross-context
                    if cross_context:
                        with st.expander("🔗 Related Context"):
                            st.write(cross_context)
            
            # Add assistant response to history
            st.session_state.messages.append({
                "role": "assistant",
                "content": response,
                "agent": agent_name,
                "cross_context": cross_context
            })
    
    def _render_analytics_panel(self):
        st.header("📈 Analytics & Insights")
        
        # Conversation analytics
        if st.session_state.messages:
            st.subheader("💬 Conversation Analytics")
            
            # Agent usage distribution
            agent_usage = {}
            for msg in st.session_state.messages:
                if msg["role"] == "assistant":
                    agent = msg.get("agent", "Unknown")
                    agent_usage[agent] = agent_usage.get(agent, 0) + 1
            
            if agent_usage:
                fig = px.pie(
                    values=list(agent_usage.values()),
                    names=list(agent_usage.keys()),
                    title="Agent Usage Distribution"
                )
                st.plotly_chart(fig, use_container_width=True)
            
            # Message timeline
            st.subheader("📅 Activity Timeline")
            timeline_data = []
            for i, msg in enumerate(st.session_state.messages):
                if msg["role"] == "assistant":
                    timeline_data.append({
                        "Message": i,
                        "Agent": msg.get("agent", "Unknown"),
                        "Length": len(msg["content"])
                    })
            
            if timeline_data:
                df = pd.DataFrame(timeline_data)
                fig = px.line(df, x="Message", y="Length", color="Agent", 
                             title="Message Length Over Time")
                st.plotly_chart(fig, use_container_width=True)
        
        # Business report display
        if hasattr(st.session_state, 'business_report'):
            st.subheader("📋 Business Report")
            st.markdown(st.session_state.business_report)
        
        # Cross-agent insights
        if hasattr(st.session_state, 'cross_insights'):
            st.subheader("🔍 Cross-Agent Insights")
            for agent, insights in st.session_state.cross_insights.items():
                with st.expander(f"{agent.title()} Insights"):
                    for insight in insights:
                        st.write(f"📌 {insight['content'][:100]}...")
                        st.caption(f"Relevance: {insight['similarity']:.2f}")
        
        # File upload and analysis
        st.subheader("📁 File Analysis")
        uploaded_file = st.file_uploader(
            "Upload data for analysis",
            type=['csv', 'xlsx', 'json', 'txt']
        )
        
        if uploaded_file:
            # Save file temporarily
            file_path = f"temp_files/{uploaded_file.name}"
            os.makedirs("temp_files", exist_ok=True)
            
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            
            st.success(f"Uploaded: {uploaded_file.name}")
            
            # Analysis options
            analysis_type = st.selectbox(
                "Analysis Type:",
                ["Data Summary", "Sales Analysis", "Customer Analysis", "Market Research"]
            )
            
            if st.button("🔍 Analyze File"):
                with st.spinner("Analyzing..."):
                    if analysis_type == "Data Summary":
                        message = f"Please analyze the data file at {file_path} and provide a comprehensive summary"
                    elif analysis_type == "Sales Analysis":
                        message = f"Analyze the sales data in {file_path} and provide insights on performance, trends, and opportunities"
                    elif analysis_type == "Customer Analysis":
                        message = f"Analyze the customer data in {file_path} for segmentation, behavior patterns, and retention insights"
                    else:  # Market Research
                        message = f"Analyze the market data in {file_path} for trends, opportunities, and competitive insights"
                    
                    result = self.coordinator.route_message(message)
                    
                    st.markdown(f"""
                    <div class="agent-card">
                        <strong>{result['agent']} Analysis:</strong><br>
                        {result['response']}
                    </div>
                    """, unsafe_allow_html=True)

if __name__ == "__main__":
    interface = AdvancedChatInterface()
    interface.run()
