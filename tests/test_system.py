import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def run_all_tests():
    """Run comprehensive system tests"""
    print("🧪 Running Virtual AI World Tests")
    print("=" * 40)
    
    tests = [
        test_imports,
        test_configuration,
        test_agent_creation,
        test_memory_system,
        test_tool_system,
        test_file_operations
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            print(f"✅ {test.__name__}")
            passed += 1
        except Exception as e:
            print(f"❌ {test.__name__}: {str(e)}")
            failed += 1
    
    print(f"\n📊 Test Results: {passed} passed, {failed} failed")
    return failed == 0

def test_imports():
    """Test all critical imports"""
    from agents.base_agent import BaseAgent, Memory, Tool
    from config.settings import settings
    assert settings is not None

def test_configuration():
    """Test configuration system"""
    from config.settings import settings
    assert hasattr(settings, 'LLM_MODEL')
    assert hasattr(settings, 'MEMORY_PATH')

def test_agent_creation():
    """Test agent creation and basic functionality"""
    from agents.base_agent import BaseAgent
    
    class TestAgent(BaseAgent):
        def __init__(self):
            super().__init__("TestAgent", "Test", "Test prompt")
    
    agent = TestAgent()
    assert agent.name == "TestAgent"
    assert len(agent.tools) > 0

def test_memory_system():
    """Test memory functionality"""
    from agents.base_agent import Memory
    
    memory = Memory("test_agent")
    memory.add_message("user", "test message")
    memory.store_knowledge("test_key", "test_value")
    
    assert len(memory.short_term) == 1
    assert memory.get_knowledge("test_key") == "test_value"

def test_tool_system():
    """Test tool system"""
    from agents.base_agent import BaseAgent, FileReaderTool
    
    class TestAgent(BaseAgent):
        def __init__(self):
            super().__init__("TestAgent", "Test", "Test prompt")
    
    agent = TestAgent()
    tools = agent.get_available_tools()
    assert len(tools) >= 2  # At least file_reader and file_writer

def test_file_operations():
    """Test file operations"""
    import tempfile
    import os
    from agents.base_agent import FileWriterTool, FileReaderTool
    
    # Create temporary file
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
        test_file = f.name
        f.write("Test content")
    
    try:
        # Test file reading
        reader = FileReaderTool()
        result = reader.execute({"file_path": test_file})
        assert result["success"] == True
        assert "Test content" in result["content"]
        
        # Test file writing
        writer = FileWriterTool()
        result = writer.execute({
            "file_path": test_file, 
            "content": "New content"
        })
        assert result["success"] == True
        
    finally:
        # Cleanup
        os.unlink(test_file)

if __name__ == "__main__":
    run_all_tests()
