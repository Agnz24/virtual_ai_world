#!/usr/bin/env python3
"""
Virtual AI World - Main Entry Point
Run with: python main.py [mode]
Modes: web, cli, test
"""

import sys
import os
import logging
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def setup_logging():
    """Set up logging configuration"""
    log_dir = project_root / "temp_files"
    log_dir.mkdir(exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_dir / "virtual_ai_world.log"),
            logging.StreamHandler(sys.stdout)
        ]
    )

def run_web_interface():
    """Run Streamlit web interface"""
    try:
        import streamlit.web.cli as stcli
        from ui.chat_interface import ChatInterface
        
        # Run streamlit
        sys.argv = ["streamlit", "run", "ui/chat_interface.py", "--server.port", "8501"]
        stcli.main()
        
    except ImportError:
        print("❌ Streamlit not installed. Install with: pip install streamlit")
        return False
    except Exception as e:
        print(f"❌ Error running web interface: {e}")
        return False

def run_cli_interface():
    """Run command line interface"""
    try:
        from ui.chat_interface import CLIInterface
        interface = CLIInterface()
        interface.run()
    except Exception as e:
        print(f"❌ Error running CLI interface: {e}")
        return False

def run_tests():
    """Run system tests"""
    try:
        from tests.test_system import run_all_tests
        run_all_tests()
    except ImportError:
        print("Running basic tests...")
        test_basic_system()

def test_basic_system():
    """Basic system test"""
    try:
        print("🧪 Testing Virtual AI World System...")
        
        # Test imports
        from agents.base_agent import BaseAgent
        from config.settings import settings
        print("✅ Core imports successful")
        
        # Test agent creation
        class TestAgent(BaseAgent):
            def __init__(self):
                super().__init__("TestAgent", "Test", "You are a test agent.")
        
        agent = TestAgent()
        print("✅ Agent creation successful")
        
        # Test basic functionality
        response = agent.process_message("Hello")
        print(f"✅ Agent response: {response[:100]}...")
        
        # Test memory
        agent.memory.store_knowledge("test_key", "test_value")
        value = agent.memory.get_knowledge("test_key")
        assert value == "test_value"
        print("✅ Memory system working")
        
        # Test tools
        tools = agent.get_available_tools()
        assert len(tools) > 0
        print(f"✅ Tools available: {len(tools)}")
        
        print("\n🎉 All basic tests passed! System is ready.")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def main():
    """Main entry point"""
    setup_logging()
    
    # Get mode from command line arguments
    mode = sys.argv[1] if len(sys.argv) > 1 else "web"
    
    print("🤖 Virtual AI World - Starting Up...")
    print(f"Mode: {mode}")
    print("=" * 50)
    
    if mode == "web":
        print("🌐 Starting web interface...")
        run_web_interface()
    elif mode == "cli":
        print("💻 Starting CLI interface...")
        run_cli_interface()
    elif mode == "test":
        print("🧪 Running tests...")
        run_tests()
    else:
        print(f"❌ Unknown mode: {mode}")
        print("Available modes: web, cli, test")
        sys.exit(1)

if __name__ == "__main__":
    main()
