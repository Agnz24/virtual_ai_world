import streamlit as st
import tempfile
import os
import sys
from streamlit_webrtc import webrtc_streamer, WebRtcMode, RTCConfiguration
import av
import threading
import queue

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.enhanced_agents import EnhancedAgentCoordinator
from tools.voice_processor import VoiceProcessor

class VoiceChatInterface:
    def __init__(self):
        self.coordinator = EnhancedAgentCoordinator()
        self.voice_processor = VoiceProcessor()
        
    def run(self):
        st.set_page_config(
            page_title="Virtual AI World - Voice Enabled",
            page_icon="🎤",
            layout="wide"
        )
        
        st.title("🎤 Virtual AI World - Voice-Enabled Chat")
        st.markdown("Talk to your AI assistants using voice commands!")
        
        # Voice controls
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            st.subheader("🎤 Voice Interface")
            
            # Audio recording
            audio_bytes = st.audio_input("Record your message")
            
            if audio_bytes:
                # Save audio to temporary file
                with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_file:
                    tmp_file.write(audio_bytes)
                    audio_file_path = tmp_file.name
                
                try:
                    # Convert speech to text
                    with st.spinner("🎧 Processing your voice..."):
                        result = self.voice_processor.speech_to_text(audio_file_path)
                    
                    if result.get("success"):
                        user_text = result["text"]
                        st.success(f"🎤 You said: {user_text}")
                        
                        # Process with AI
                        with st.spinner("🤖 AI is thinking..."):
                            ai_result = self.coordinator.route_message(user_text)
                        
                        # Display AI response
                        st.markdown(f"""
                        <div style="background-color: #f0f2f6; padding: 15px; border-radius: 10px; margin: 10px 0;">
                            <strong>🤖 {ai_result['agent']}:</strong><br>
                            {ai_result['response']}
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Convert AI response to speech
                        if st.button("🔊 Hear AI Response"):
                            with st.spinner("🗣️ Converting to speech..."):
                                tts_result = self.voice_processor.text_to_speech(ai_result['response'])
                                if tts_result.get("success"):
                                    st.success("✅ AI response spoken!")
                                else:
                                    st.error(f"TTS Error: {tts_result.get('error')}")
                    
                    else:
                        st.error(f"❌ Speech recognition failed: {result.get('error')}")
                
                finally:
                    # Clean up temporary file
                    if os.path.exists(audio_file_path):
                        os.unlink(audio_file_path)
        
        # Traditional text chat as fallback
        st.markdown("---")
        st.subheader("💬 Text Chat (Alternative)")
        
        # Initialize chat history
        if "voice_messages" not in st.session_state:
            st.session_state.voice_messages = []
        
        # Display chat history
        for message in st.session_state.voice_messages:
            with st.chat_message(message["role"]):
                if message["role"] == "assistant":
                    st.write(f"**{message.get('agent', 'AI')}:** {message['content']}")
                else:
                    st.write(message["content"])
        
        # Chat input
        if prompt := st.chat_input("Type your message here..."):
            # Add user message
            st.session_state.voice_messages.append({"role": "user", "content": prompt})
            
            with st.chat_message("user"):
                st.write(prompt)
            
            # Get AI response
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    result = self.coordinator.route_message(prompt)
                    st.write(f"**{result['agent']}:** {result['response']}")
            
            # Add AI response
            st.session_state.voice_messages.append({
                "role": "assistant",
                "content": result['response'],
                "agent": result['agent']
            })

if __name__ == "__main__":
    interface = VoiceChatInterface()
    interface.run()
