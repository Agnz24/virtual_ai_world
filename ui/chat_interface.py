# ui/chat_interface.py
import streamlit as st
import json
from datetime import datetime
import sys
import os

# Add the parent directory to the path so we can import our agents
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.specialized_agents import AgentCoordinator

class ChatInterface:
    def __init__(self):
        self.coordinator = AgentCoordinator()
        
    def run(self):
        st.set_page_config(
            page_title="Virtual AI World",
            page_icon="🤖",
            layout="wide"
        )
        
        st.title("🤖 Virtual AI World - Your Personal AI Assistant System")
        st.markdown("---")
        
        # Sidebar for agent selection and status
        with st.sidebar:
            st.header("🎯 Agent Control")
            
            # Agent selection
            agent_options = ["Auto-Route"] + list(self.coordinator.agents.keys())
            selected_agent = st.selectbox(
                "Choose Agent:",
                agent_options,
                format_func=lambda x: x.title() if x != "Auto-Route" else "🎯 Auto-Route"
            )
            
            st.markdown("---")
            
            # Agent status
            st.header("📊 Agent Status")
            status = self.coordinator.get_agent_status()
            
            for agent_name, info in status.items():
                with st.expander(f"{info['name']} ({info['role']})"):
                    st.write(f"**Messages:** {info['short_term_memory']}")
                    st.write(f"**Knowledge Items:** {info['long_term_memory']}")
                    st.write(f"**Tools Available:** {info['available_tools']}")
            
            st.markdown("---")
            
            # Memory management
            st.header("💾 Memory Management")
            if st.button("💾 Save All Memories"):
                self.coordinator.save_all_memories()
                st.success("Memories saved!")
            
            if st.button("📁 Load All Memories"):
                self.coordinator.load_all_memories()
                st.success("Memories loaded!")
        
        # Main chat interface
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.header("💬 Chat with Your AI Assistants")
            
            # Initialize chat history in session state
            if "messages" not in st.session_state:
                st.session_state.messages = []
            
            # Display chat history
            for message in st.session_state.messages:
                with st.chat_message(message["role"]):
                    if message["role"] == "assistant":
                        st.write(f"**{message['agent']}:** {message['content']}")
                    else:
                        st.write(message["content"])
            
            # Chat input
            if prompt := st.chat_input("Type your message here..."):
                # Add user message to chat history
                st.session_state.messages.append({"role": "user", "content": prompt})
                
                # Display user message
                with st.chat_message("user"):
                    st.write(prompt)
                
                # Get agent response
                with st.chat_message("assistant"):
                    with st.spinner("Thinking..."):
                        if selected_agent == "Auto-Route":
                            result = self.coordinator.route_message(prompt)
                        else:
                            result = self.coordinator.route_message(prompt, selected_agent)
                        
                        agent_name = result["agent"]
                        response = result["response"]
                        
                        st.write(f"**{agent_name}:** {response}")
                
                # Add assistant response to chat history
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": response,
                    "agent": agent_name
                })
        
        with col2:
            st.header("🔧 Quick Actions")
            
            # Quick action buttons based on active agent
            active_agent_name = getattr(self.coordinator, 'active_agent', 'SalesAgent')
            
            if active_agent_name == "SalesAgent":
                st.subheader("📈 Sales Actions")
                
                if st.button("📋 View Pipeline"):
                    result = self.coordinator.route_message("Show me the current sales pipeline", "sales")
                    st.write(result["response"])
                
                if st.button("➕ Add Lead"):
                    st.write("Use chat: 'Add a new lead with name [Name], company [Company]'")
                
                if st.button("💰 Calculate Commission"):
                    st.write("Use chat: 'Calculate commission for $X at Y% rate'")
            
            elif active_agent_name == "StrategyAgent":
                st.subheader("🎯 Strategy Actions")
                
                if st.button("📊 Market Analysis"):
                    result = self.coordinator.route_message("Provide market analysis overview", "strategy")
                    st.write(result["response"])
                
                if st.button("🏢 Competitor Research"):
                    st.write("Use chat: 'Research competitor [Company Name]'")
                
                if st.button("🎯 Set Goal"):
                    st.write("Use chat: 'Set strategic goal: [Your Goal]'")
            
            elif active_agent_name == "CRMAgent":
                st.subheader("👥 CRM Actions")
                
                if st.button("👤 Customer Summary"):
                    result = self.coordinator.route_message("Show customer overview", "crm")
                    st.write(result["response"])
                
                if st.button("📝 Log Interaction"):
                    st.write("Use chat: 'Log interaction with customer [ID]: [Notes]'")
                
                if st.button("⏰ Schedule Follow-up"):
                    st.write("Use chat: 'Schedule follow-up with [Customer] on [Date]'")
            
            st.markdown("---")
            
            # File upload
            st.subheader("📁 File Upload")
            uploaded_file = st.file_uploader(
                "Upload a file for analysis",
                type=['txt', 'csv', 'json']
            )
            
            if uploaded_file is not None:
                # Save uploaded file temporarily
                file_path = f"temp_{uploaded_file.name}"
                with open(file_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                
                st.success(f"File uploaded: {uploaded_file.name}")
                
                # Analyze file based on type
                if uploaded_file.name.endswith('.csv'):
                    if st.button("📊 Analyze CSV"):
                        message = f"Please analyze the CSV file at {file_path}"
                        result = self.coordinator.route_message(message)
                        st.write(f"**{result['agent']}:** {result['response']}")
                
                elif uploaded_file.name.endswith('.txt'):
                    if st.button("📖 Read Text File"):
                        message = f"Please read and summarize the text file at {file_path}"
                        result = self.coordinator.route_message(message)
                        st.write(f"**{result['agent']}:** {result['response']}")

# Alternative CLI interface for testing without Streamlit
class CLIInterface:
    def __init__(self):
        self.coordinator = AgentCoordinator()
    
    def run(self):
        print("🤖 Virtual AI World - CLI Interface")
        print("=" * 50)
        print("Available commands:")
        print("- Type your message to chat with agents")
        print("- Type 'status' to see agent status")
        print("- Type 'switch [agent]' to switch agents (sales/strategy/crm)")
        print("- Type 'save' to save memories")
        print("- Type 'load' to load memories")
        print("- Type 'quit' to exit")
        print("=" * 50)
        
        current_agent = None
        
        while True:
            try:
                user_input = input(f"\n[{current_agent or 'Auto'}] You: ").strip()
                
                if user_input.lower() == 'quit':
                    print("Goodbye! 👋")
                    break
                
                elif user_input.lower() == 'status':
                    status = self.coordinator.get_agent_status()
                    print("\n📊 Agent Status:")
                    for name, info in status.items():
                        print(f"  {info['name']}: {info['short_term_memory']} messages, {info['available_tools']} tools")
                
                elif user_input.lower().startswith('switch '):
                    agent_name = user_input.split(' ', 1)[1]
                    if agent_name in self.coordinator.agents:
                        current_agent = agent_name
                        print(f"Switched to {agent_name} agent")
                    else:
                        print(f"Unknown agent: {agent_name}")
                
                elif user_input.lower() == 'save':
                    self.coordinator.save_all_memories()
                    print("💾 All memories saved!")
                
                elif user_input.lower() == 'load':
                    self.coordinator.load_all_memories()
                    print("📁 All memories loaded!")
                
                elif user_input:
                    result = self.coordinator.route_message(user_input, current_agent)
                    print(f"\n🤖 {result['agent']}: {result['response']}")
                
            except KeyboardInterrupt:
                print("\n\nGoodbye! 👋")
                break
            except Exception as e:
                print(f"Error: {str(e)}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "cli":
        # Run CLI interface
        interface = CLIInterface()
        interface.run()
    else:
        # Run Streamlit interface
        try:
            interface = ChatInterface()
            interface.run()
        except ImportError:
            print("Streamlit not installed. Running CLI interface instead...")
            interface = CLIInterface()
            interface.run()
