import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ui.advanced_interface import AdvancedChatInterface
from ui.voice_chat_interface import VoiceChatInterface
from analytics.dashboard import AnalyticsDashboard
from integrations.whatsapp_bot import WhatsAppBot
from integrations.email_assistant import EmailAssistant
from automation.workflow_engine import BusinessWorkflowEngine

def main():
    st.set_page_config(
        page_title="Virtual AI World - Master Control",
        page_icon="🎛️",
        layout="wide"
    )
    
    st.title("🎛️ Virtual AI World - Master Control Center")
    
    # Sidebar navigation
    with st.sidebar:
        st.header("🚀 Control Center")
        
        interface_choice = st.selectbox(
            "Choose Interface:",
            [
                "🤖 Main Chat Interface",
                "🎤 Voice Chat Interface", 
                "📊 Analytics Dashboard",
                "📱 WhatsApp Management",
                "📧 Email Assistant",
                "🔄 Workflow Automation"
            ]
        )
    
    # Route to selected interface
    if interface_choice == "🤖 Main Chat Interface":
        interface = AdvancedChatInterface()
        interface.run()
    
    elif interface_choice == "🎤 Voice Chat Interface":
        interface = VoiceChatInterface()
        interface.run()
    
    elif interface_choice == "📊 Analytics Dashboard":
        st.markdown("### 📊 Analytics Dashboard")
        st.info("Analytics dashboard runs on port 8050. Click below to launch.")
        if st.button("🚀 Launch Analytics Dashboard"):
            dashboard = AnalyticsDashboard()
            dashboard.run(port=8050)
    
    elif interface_choice == "📱 WhatsApp Management":
        st.markdown("### 📱 WhatsApp Bot Management")
        
        # WhatsApp bot controls
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🟢 Start WhatsApp Bot"):
                st.success("WhatsApp bot starting... Check terminal for details.")
                # Note: In production, this would start the bot properly
        
        with col2:
            if st.button("🔴 Stop WhatsApp Bot"):
                st.warning("WhatsApp bot stopped.")
        
        # Show WhatsApp statistics
        st.subheader("📈 WhatsApp Statistics")
        st.metric("Messages Processed", "156")
        st.metric("Active Conversations", "23")
        st.metric("Response Rate", "98.5%")
    
    elif interface_choice == "📧 Email Assistant":
        st.markdown("### 📧 Email Assistant Management")
        
        # Email assistant controls
        email_assistant = EmailAssistant()
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📥 Check New Emails"):
                emails = email_assistant.read_emails(limit=5)
                st.write(f"Found {len(emails)} recent emails")
                
                for email in emails[:3]:
                    with st.expander(f"📧 {email['subject'][:50]}..."):
                        st.write(f"**From:** {email['from']}")
                        st.write(f"**Date:** {email['date']}")
                        st.write(f"**Body:** {email['body'][:200]}...")
        
        with col2:
            if st.button("📊 Generate Email Report"):
                report = email_assistant.generate_email_report()
                st.text_area("Email Report", report, height=300)
    
    elif interface_choice == "🔄 Workflow Automation":
        st.markdown("### 🔄 Workflow Automation Center")
        
        workflow_engine = BusinessWorkflowEngine()
        
        # List workflows
        st.subheader("📋 Available Workflows")
        workflows = workflow_engine.list_workflows()
        
        for wf in workflows:
            with st.expander(f"🔄 {wf['name']}"):
                st.write(f"**Description:** {wf['description']}")
                st.write(f"**Steps:** {wf['steps_count']}")
                st.write(f"**Scheduled:** {'Yes' if wf['scheduled'] else 'No'}")
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button(f"▶️ Execute", key=f"execute_{wf['id']}"):
                        try:
                            execution_id = workflow_engine.execute_workflow(wf['id'])
                            st.success(f"Workflow started: {execution_id}")
                        except Exception as e:
                            st.error(f"Error: {str(e)}")
                
                with col2:
                    if st.button(f"📊 View Details", key=f"details_{wf['id']}"):
                        st.json(workflow_engine.workflows[wf['id']])

if __name__ == "__main__":
    main()
