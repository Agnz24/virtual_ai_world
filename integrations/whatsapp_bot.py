from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from twilio.rest import Client
import os
import sys
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agents.enhanced_agents import EnhancedAgentCoordinator

app = Flask(__name__)

class WhatsAppBot:
    def __init__(self):
        # Twilio credentials
        self.account_sid = os.getenv('TWILIO_ACCOUNT_SID')
        self.auth_token = os.getenv('TWILIO_AUTH_TOKEN')
        self.client = Client(self.account_sid, self.auth_token)
        
        # AI Coordinator
        self.coordinator = EnhancedAgentCoordinator()
        
        # User sessions (in production, use a database)
        self.user_sessions = {}
        
        self.logger = logging.getLogger("WhatsAppBot")
    
    def process_message(self, from_number: str, message_body: str) -> str:
        """Process incoming WhatsApp message"""
        try:
            # Get or create user session
            if from_number not in self.user_sessions:
                self.user_sessions[from_number] = {
                    "conversation_count": 0,
                    "preferred_agent": None,
                    "context": {}
                }
            
            session = self.user_sessions[from_number]
            session["conversation_count"] += 1
            
            # Handle special commands
            if message_body.lower().startswith('/'):
                return self._handle_command(from_number, message_body)
            
            # Process with AI
            result = self.coordinator.route_message(
                message_body, 
                session.get("preferred_agent")
            )
            
            # Format response for WhatsApp
            response = f"🤖 *{result['agent']}*\n\n{result['response']}"
            
            # Add quick action buttons for WhatsApp
            if result['agent'] == 'SalesAgent':
                response += "\n\n📊 Type '/pipeline' for sales pipeline"
            elif result['agent'] == 'StrategyAgent':
                response += "\n\n🎯 Type '/analysis' for market analysis"
            elif result['agent'] == 'CRMAgent':
                response += "\n\n👥 Type '/customers' for customer insights"
            
            return response
            
        except Exception as e:
            self.logger.error(f"Error processing message: {e}")
            return "❌ Sorry, I encountered an error. Please try again."
    
    def _handle_command(self, from_number: str, command: str) -> str:
        """Handle special WhatsApp commands"""
        command = command.lower().strip()
        
        if command == '/help':
            return """
🤖 *Virtual AI World - Commands*

*Basic Commands:*
- Just type your question naturally!
- I can help with sales, strategy, and customer management

*Special Commands:*
- `/sales` - Switch to Sales Agent
- `/strategy` - Switch to Strategy Agent  
- `/crm` - Switch to CRM Agent
- `/pipeline` - View sales pipeline
- `/analysis` - Get market analysis
- `/customers` - Customer insights
- `/help` - Show this help

*Examples:*
- "Calculate ROI for $50K investment"
- "Analyze our market position"
- "Show customer satisfaction metrics"
            """
        
        elif command == '/sales':
            self.user_sessions[from_number]["preferred_agent"] = "sales"
            return "🎯 Switched to Sales Agent. I can help with leads, deals, and revenue optimization!"
        
        elif command == '/strategy':
            self.user_sessions[from_number]["preferred_agent"] = "strategy"
            return "📊 Switched to Strategy Agent. I can help with market analysis and strategic planning!"
        
        elif command == '/crm':
            self.user_sessions[from_number]["preferred_agent"] = "crm"
            return "👥 Switched to CRM Agent. I can help with customer management and analytics!"
        
        elif command == '/pipeline':
            result = self.coordinator.route_message("Show me the current sales pipeline", "sales")
            return f"📊 *Sales Pipeline*\n\n{result['response']}"
        
        elif command == '/analysis':
            result = self.coordinator.route_message("Provide a market analysis summary", "strategy")
            return f"🎯 *Market Analysis*\n\n{result['response']}"
        
        elif command == '/customers':
            result = self.coordinator.route_message("Show customer insights and metrics", "crm")
            return f"👥 *Customer Insights*\n\n{result['response']}"
        
        else:
            return "❓ Unknown command. Type `/help` for available commands."
    
    def send_message(self, to_number: str, message: str):
        """Send message via WhatsApp"""
        try:
            message = self.client.messages.create(
                body=message,
                from_='whatsapp:+14155238886',  # Twilio Sandbox number
                to=f'whatsapp:{to_number}'
            )
            return {"success": True, "message_sid": message.sid}
        except Exception as e:
            return {"error": str(e)}

# Initialize bot
whatsapp_bot = WhatsAppBot()

@app.route("/webhook", methods=['POST'])
def webhook():
    """Handle incoming WhatsApp messages"""
    # Get message details
    from_number = request.values.get('From', '').replace('whatsapp:', '')
    message_body = request.values.get('Body', '')
    
    # Process message
    response_text = whatsapp_bot.process_message(from_number, message_body)
    
    # Create Twilio response
    resp = MessagingResponse()
    resp.message(response_text)
    
    return str(resp)

@app.route("/send", methods=['POST'])
def send_message():
    """API endpoint to send messages"""
    data = request.json
    to_number = data.get('to')
    message = data.get('message')
    
    if not to_number or not message:
        return {"error": "Missing 'to' or 'message' parameter"}, 400
    
    result = whatsapp_bot.send_message(to_number, message)
    return result

@app.route("/health", methods=['GET'])
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "WhatsApp Bot"}

if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(level=logging.INFO)
    
    print("🟢 WhatsApp Bot starting...")
    print("Make sure to set these environment variables:")
    print("- TWILIO_ACCOUNT_SID")
    print("- TWILIO_AUTH_TOKEN")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
