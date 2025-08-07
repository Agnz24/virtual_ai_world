#!/usr/bin/env python3
"""
WhatsApp Integration Setup Script
"""

import os
import subprocess
import sys

def check_ngrok():
    """Check if ngrok is installed"""
    try:
        result = subprocess.run(['ngrok', 'version'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ ngrok is installed")
            return True
    except FileNotFoundError:
        pass
    
    print("❌ ngrok not found. Installing...")
    
    # Installation instructions
    print("""
To install ngrok:

macOS: brew install ngrok
Windows: Download from https://ngrok.com/download
Linux: 
  curl -s https://ngrok-agent.s3.amazonaws.com/ngrok.asc | sudo tee /etc/apt/trusted.gpg.d/ngrok.asc >/dev/null
  echo "deb https://ngrok-agent.s3.amazonaws.com buster main" | sudo tee /etc/apt/sources.list.d/ngrok.list
  sudo apt update && sudo apt install ngrok
    """)
    
    return False

def setup_twilio():
    """Setup instructions for Twilio"""
    print("""
🔧 Twilio WhatsApp Setup Instructions:

1. Create Twilio Account:
   - Go to https://www.twilio.com/
   - Sign up for free account
   - Get Account SID and Auth Token

2. Enable WhatsApp Sandbox:
   - Go to Console > Messaging > Try it out > Send a WhatsApp message
   - Follow sandbox setup instructions
   - Note the sandbox number: +1 415 523 8886

3. Configure Webhook:
   - In Twilio Console, go to WhatsApp Sandbox settings
   - Set webhook URL to: https://your-ngrok-url.ngrok.io/webhook
   - Save configuration

4. Update .env file:
   - Add your TWILIO_ACCOUNT_SID
   - Add your TWILIO_AUTH_TOKEN
    """)

def start_tunnel():
    """Start ngrok tunnel"""
    print("🚀 Starting ngrok tunnel...")
    
    try:
        # Start ngrok in background
        process = subprocess.Popen(['ngrok', 'http', '5000'], 
                                 stdout=subprocess.PIPE, 
                                 stderr=subprocess.PIPE)
        
        print("✅ ngrok tunnel started on port 5000")
        print("🌐 Your webhook URL will be: https://YOUR-NGROK-URL.ngrok.io/webhook")
        print("📱 Update this URL in your Twilio WhatsApp sandbox settings")
        
        return process
        
    except Exception as e:
        print(f"❌ Error starting ngrok: {e}")
        return None

def main():
    print("🤖 WhatsApp Integration Setup")
    print("=" * 40)
    
    # Check dependencies
    if not check_ngrok():
        print("Please install ngrok first, then run this script again.")
        sys.exit(1)
    
    # Show Twilio setup instructions
    setup_twilio()
    
    # Ask if user wants to start tunnel
    response = input("\nStart ngrok tunnel now? (y/n): ").lower()
    if response == 'y':
        tunnel_process = start_tunnel()
        
        if tunnel_process:
            try:
                print("\n🟢 Tunnel is running. Press Ctrl+C to stop.")
                tunnel_process.wait()
            except KeyboardInterrupt:
                print("\n🛑 Stopping tunnel...")
                tunnel_process.terminate()
    
    print("\n🎉 WhatsApp setup complete!")
    print("Next steps:")
    print("1. Update your .env file with Twilio credentials")
    print("2. Update webhook URL in Twilio console")
    print("3. Run: python integrations/whatsapp_bot.py")

if __name__ == "__main__":
    main()
