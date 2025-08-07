#!/usr/bin/env python3

import subprocess
import sys
import time
import os

def launch_service(command, name, port=None):
    print(f"🚀 Starting {name}...")
    
    try:
        if port:
            print(f"   URL: http://localhost:{port}")
        
        process = subprocess.Popen(command, shell=True)
        time.sleep(2)  # Give service time to start
        
        return process
    except Exception as e:
        print(f"❌ Failed to start {name}: {str(e)}")
        return None

def main():
    print("🤖 Virtual AI World - Complete System Launcher")
    print("=" * 50)
    
    services = []
    
    # Launch main interface
    main_interface = launch_service(
        "streamlit run ui/master_control.py --server.port 8501",
        "Master Control Interface",
        8501
    )
    if main_interface:
        services.append(("Master Control", main_interface))
    
    # Launch analytics dashboard
    analytics = launch_service(
        "python analytics/dashboard.py",
        "Analytics Dashboard",
        8050
    )
    if analytics:
        services.append(("Analytics Dashboard", analytics))
    
    # Launch WhatsApp bot
    whatsapp = launch_service(
        "python integrations/whatsapp_bot.py",
        "WhatsApp Bot",
        5000
    )
    if whatsapp:
        services.append(("WhatsApp Bot", whatsapp))
    
    print("\n🎉 All services launched successfully!")
    print("\nAccess your Virtual AI World:")
    print("🎛️  Master Control: http://localhost:8501")
    print("📊 Analytics: http://localhost:8050") 
    print("📱 WhatsApp Webhook: http://localhost:5000/webhook")
    
    try:
        print("\n🔥 System is running! Press Ctrl+C to stop all services.")
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Shutting down all services...")
        for name, process in services:
            print(f"   Stopping {name}...")
            process.terminate()
        
        print("✅ All services stopped. Goodbye!")

if __name__ == "__main__":
    main()
