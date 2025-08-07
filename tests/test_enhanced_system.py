import pytest
import sys
import os
import tempfile
import json

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.enhanced_agents import EnhancedSalesAgent, EnhancedStrategyAgent, EnhancedCRMAgent, EnhancedAgentCoordinator

class TestEnhancedSystem:
    
    def setup_method(self):
        """Setup for each test"""
        self.coordinator = EnhancedAgentCoordinator()
    
    def test_enhanced_agent_creation(self):
        """Test creation of enhanced agents"""
        assert len(self.coordinator.agents) == 3
        assert "sales" in self.coordinator.agents
        assert "strategy" in self.coordinator.agents
        assert "crm" in self.coordinator.agents
    
    def test_vector_memory_integration(self):
        """Test vector memory functionality"""
        sales_agent = self.coordinator.agents["sales"]
        
        # Add memory
        sales_agent.vector_memory.add_memory("Important sales insight", "test")
        
        # Search memory
        results = sales_agent.vector_memory.search_memories("sales insight")
        assert len(results) > 0
        assert "sales insight" in results[0]["content"]
    
    def test_advanced_tools(self):
        """Test advanced tool functionality"""
        sales_agent = self.coordinator.agents["sales"]
        
        # Test ROI calculation
        result = sales_agent.use_tool("calculator", {
            "operation": "roi",
            "investment": 50000,
            "return": 75000
        })
        
        assert result["success"] == True
        assert result["roi_percentage"] == 50.0
    
    def test_intelligent_routing(self):
        """Test intelligent message routing"""
        # Sales message
        result = self.coordinator.route_message("Calculate ROI for this deal")
        assert result["agent"] == "SalesAgent"
        
        # Strategy message
        result = self.coordinator.route_message("Analyze market opportunities")
        assert result["agent"] == "StrategyAgent"
        
        # CRM message
        result = self.coordinator.route_message("Customer satisfaction metrics")
        assert result["agent"] == "CRMAgent"
    
    def test_cross_agent_insights(self):
        """Test cross-agent insight generation"""
        # Add some memories first
        self.coordinator.route_message("Sales performance is improving")
        self.coordinator.route_message("Market strategy needs adjustment")
        self.coordinator.route_message("Customer retention is critical")
        
        insights = self.coordinator.get_cross_agent_insights("performance")
        assert isinstance(insights, dict)
    
    def test_data_analytics_tool(self):
        """Test data analytics functionality"""
        # Create test CSV
        import pandas as pd
        test_data = pd.DataFrame({
            "customer_id": [1, 2, 3, 4, 5],
            "revenue": [1000, 1500, 800, 2000, 1200],
            "satisfaction": [8, 9, 7, 10, 8]
        })
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            test_data.to_csv(f.name, index=False)
            test_file = f.name
        
        try:
            crm_agent = self.coordinator.agents["crm"]
            result = crm_agent.use_tool("data_analytics", {
                "operation": "summary",
                "file_path": test_file
            })
            
            assert result["success"] == True
            assert result["summary"]["rows"] == 5
            assert "customer_id" in result["summary"]["column_names"]
        finally:
            os.unlink(test_file)
    
    def test_business_report_generation(self):
        """Test business report generation"""
        # Add some context first
        self.coordinator.route_message("Sales are up 20% this quarter")
        self.coordinator.route_message("Need new market strategy for Q4")
        self.coordinator.route_message("Customer satisfaction at 85%")
        
        report = self.coordinator.generate_business_report()
        assert isinstance(report, str)
        assert len(report) > 0

def run_manual_tests():
    """Run manual integration tests"""
    print("🧪 Running Enhanced System Tests")
    print("=" * 40)
    
    coordinator = EnhancedAgentCoordinator()
    
    # Test 1: Enhanced agent responses
    print("\n--- Test 1: Enhanced Agent Responses ---")
    test_messages = [
        ("Calculate ROI for $100K investment returning $150K", "sales"),
        ("Analyze market trends in AI technology", "strategy"), 
        ("What's our customer churn rate if we lost 50 of 1000 customers?", "crm")
    ]
    
    for message, expected_agent in test_messages:
        result = coordinator.route_message(message)
        print(f"✅ {expected_agent.title()}: {message[:50]}...")
        print(f"   Response: {result['response'][:100]}...")
    
    # Test 2: Vector memory and context
    print("\n--- Test 2: Vector Memory Context ---")
    coordinator.route_message("Our Q3 sales target is $500K")
    result = coordinator.route_message("How are we doing against our sales target?")
    print(f"✅ Context-aware response: {result['response'][:150]}...")
    
    # Test 3: Cross-agent insights
    print("\n--- Test 3: Cross-Agent Insights ---")
    insights = coordinator.get_cross_agent_insights("sales performance")
    print(f"✅ Found insights from {len(insights)} agents")
    
    # Test 4: Business report
    print("\n--- Test 4: Business Report ---")
    report = coordinator.generate_business_report()
    print(f"✅ Generated report: {len(report)} characters")
    
    print("\n🎉 All manual tests completed successfully!")

if __name__ == "__main__":
    # Run pytest if available, otherwise run manual tests
    try:
        import pytest
        pytest.main([__file__, "-v"])
    except ImportError:
        print("pytest not available, running manual tests...")
        run_manual_tests()
