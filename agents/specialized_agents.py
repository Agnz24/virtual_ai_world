# agents/specialized_agents.py
from agents.base_agent import BaseAgent, Tool
import json
import csv
import io
from typing import Dict, List
from datetime import datetime, timedelta

class WebSearchTool(Tool):
    """Tool for web searching - placeholder for now"""
    def __init__(self):
        super().__init__("web_search", "Search the web for information")
    
    def execute(self, params: Dict) -> Dict:
        query = params.get("query", "")
        # This would integrate with actual search API
        return {
            "success": True,
            "results": f"Mock search results for: {query}",
            "query": query
        }

class CalculatorTool(Tool):
    """Simple calculator tool"""
    def __init__(self):
        super().__init__("calculator", "Perform basic calculations")
    
    def execute(self, params: Dict) -> Dict:
        try:
            expression = params.get("expression", "")
            # Safe evaluation of basic math expressions
            allowed_chars = set('0123456789+-*/.() ')
            if not all(c in allowed_chars for c in expression):
                return {"error": "Invalid characters in expression"}
            
            result = eval(expression)
            return {
                "success": True,
                "result": result,
                "expression": expression
            }
        except Exception as e:
            return {"error": str(e)}

class DataProcessorTool(Tool):
    """Tool for processing CSV and basic data operations"""
    def __init__(self):
        super().__init__("data_processor", "Process CSV files and data")
    
    def execute(self, params: Dict) -> Dict:
        try:
            operation = params.get("operation")
            
            if operation == "read_csv":
                file_path = params.get("file_path")
                with open(file_path, 'r') as f:
                    reader = csv.DictReader(f)
                    data = list(reader)
                return {"success": True, "data": data}
            
            elif operation == "analyze_csv":
                file_path = params.get("file_path")
                with open(file_path, 'r') as f:
                    reader = csv.DictReader(f)
                    data = list(reader)
                
                analysis = {
                    "rows": len(data),
                    "columns": list(data[0].keys()) if data else [],
                    "sample": data[:3] if data else []
                }
                return {"success": True, "analysis": analysis}
            
            return {"error": "Unknown operation"}
            
        except Exception as e:
            return {"error": str(e)}

class SalesAgent(BaseAgent):
    """Specialized agent for sales activities"""
    
    def __init__(self):
        system_prompt = """
You are a Sales Assistant AI. Your role is to help with:
- Lead qualification and management
- Sales pipeline tracking
- Customer relationship management
- Sales analytics and reporting
- Proposal and quote generation
- Follow-up scheduling

You are professional, persuasive, and data-driven in your approach.
Always focus on helping close deals and nurture customer relationships.
"""
        super().__init__("SalesAgent", "Sales Assistant", system_prompt)
        
        # Add sales-specific tools
        self.add_tool(WebSearchTool())
        self.add_tool(CalculatorTool())
        self.add_tool(DataProcessorTool())
        
        # Initialize sales-specific memory
        self.memory.store_knowledge("leads", [])
        self.memory.store_knowledge("deals", [])
        self.memory.store_knowledge("customers", {})
    
    def add_lead(self, lead_data: Dict):
        """Add a new lead"""
        leads = self.memory.get_knowledge("leads") or []
        lead_data["id"] = len(leads) + 1
        lead_data["created_at"] = datetime.now().isoformat()
        lead_data["status"] = "new"
        leads.append(lead_data)
        self.memory.store_knowledge("leads", leads)
        return lead_data["id"]
    
    def update_lead_status(self, lead_id: int, status: str):
        """Update lead status"""
        leads = self.memory.get_knowledge("leads") or []
        for lead in leads:
            if lead["id"] == lead_id:
                lead["status"] = status
                lead["updated_at"] = datetime.now().isoformat()
                break
        self.memory.store_knowledge("leads", leads)
    
    def get_sales_pipeline(self):
        """Get current sales pipeline"""
        leads = self.memory.get_knowledge("leads") or []
        deals = self.memory.get_knowledge("deals") or []
        
        pipeline = {
            "total_leads": len(leads),
            "new_leads": len([l for l in leads if l["status"] == "new"]),
            "qualified_leads": len([l for l in leads if l["status"] == "qualified"]),
            "active_deals": len([d for d in deals if d["status"] == "active"]),
            "total_deal_value": sum(d.get("value", 0) for d in deals if d["status"] == "active")
        }
        return pipeline
    
    def _generate_response(self, prompt: str) -> str:
        """Generate sales-focused responses"""
        # This would integrate with your chosen LLM (Ollama, etc.)
        # For now, providing intelligent mock responses based on prompt content
        
        if "lead" in prompt.lower():
            if "add" in prompt.lower() or "new" in prompt.lower():
                return "I can help you add a new lead. Please provide the lead's name, company, email, and phone number."
            elif "status" in prompt.lower():
                pipeline = self.get_sales_pipeline()
                return f"Current pipeline: {pipeline['total_leads']} total leads, {pipeline['new_leads']} new, {pipeline['qualified_leads']} qualified."
        
        elif "pipeline" in prompt.lower() or "deals" in prompt.lower():
            pipeline = self.get_sales_pipeline()
            return f"Sales Pipeline Summary:\n- Total Leads: {pipeline['total_leads']}\n- New Leads: {pipeline['new_leads']}\n- Qualified Leads: {pipeline['qualified_leads']}\n- Active Deals: {pipeline['active_deals']}\n- Total Deal Value: ${pipeline['total_deal_value']:,}"
        
        elif "calculate" in prompt.lower() or "commission" in prompt.lower():
            return "TOOL_USE: calculator | expression: "
        
        elif "search" in prompt.lower() and ("company" in prompt.lower() or "prospect" in prompt.lower()):
            return "TOOL_USE: web_search | query: "
        
        else:
            return f"Hello! I'm your Sales Assistant. I can help you with lead management, pipeline tracking, deal analysis, and sales research. What would you like to work on today?"

class StrategyAgent(BaseAgent):
    """Specialized agent for strategic planning and analysis"""
    
    def __init__(self):
        system_prompt = """
You are a Strategy Consultant AI. Your role is to help with:
- Market analysis and competitive intelligence
- Strategic planning and roadmap development
- Business model analysis
- Growth strategy recommendations
- Risk assessment and mitigation
- Performance metrics and KPI tracking

You think analytically, consider multiple perspectives, and provide data-driven insights.
Focus on long-term thinking and strategic advantage.
"""
        super().__init__("StrategyAgent", "Strategy Consultant", system_prompt)
        
        # Add strategy-specific tools
        self.add_tool(WebSearchTool())
        self.add_tool(DataProcessorTool())
        
        # Initialize strategy-specific memory
        self.memory.store_knowledge("market_analysis", {})
        self.memory.store_knowledge("competitors", [])
        self.memory.store_knowledge("strategic_goals", [])
    
    def analyze_market(self, market_data: Dict):
        """Store and analyze market data"""
        analysis = self.memory.get_knowledge("market_analysis") or {}
        analysis.update(market_data)
        analysis["last_updated"] = datetime.now().isoformat()
        self.memory.store_knowledge("market_analysis", analysis)
    
    def add_competitor(self, competitor_data: Dict):
        """Add competitor information"""
        competitors = self.memory.get_knowledge("competitors") or []
        competitor_data["added_at"] = datetime.now().isoformat()
        competitors.append(competitor_data)
        self.memory.store_knowledge("competitors", competitors)
    
    def set_strategic_goal(self, goal: str, target_date: str, metrics: List[str]):
        """Set a strategic goal"""
        goals = self.memory.get_knowledge("strategic_goals") or []
        goal_data = {
            "id": len(goals) + 1,
            "goal": goal,
            "target_date": target_date,
            "metrics": metrics,
            "created_at": datetime.now().isoformat(),
            "status": "active"
        }
        goals.append(goal_data)
        self.memory.store_knowledge("strategic_goals", goals)
        return goal_data["id"]
    
    def _generate_response(self, prompt: str) -> str:
        """Generate strategy-focused responses"""
        if "market" in prompt.lower() and "analysis" in prompt.lower():
            return "I can help you analyze market conditions. Would you like me to research a specific market segment or analyze data you have?"
        
        elif "competitor" in prompt.lower():
            competitors = self.memory.get_knowledge("competitors") or []
            if competitors:
                return f"I'm tracking {len(competitors)} competitors. Would you like me to research additional competitors or analyze existing ones?"
            else:
                return "I can help you research and analyze competitors. What companies should we focus on?"
        
        elif "goal" in prompt.lower() or "strategy" in prompt.lower():
            goals = self.memory.get_knowledge("strategic_goals") or []
            return f"Current strategic goals: {len(goals)}. I can help you set new goals, track progress, or develop strategic plans."
        
        elif "search" in prompt.lower() or "research" in prompt.lower():
            return "TOOL_USE: web_search | query: "
        
        elif "data" in prompt.lower() and ("analyze" in prompt.lower() or "csv" in prompt.lower()):
            return "TOOL_USE: data_processor | operation: analyze_csv, file_path: "
        
        else:
            return "Hello! I'm your Strategy Consultant. I can help with market analysis, competitive intelligence, strategic planning, and business insights. What strategic challenge are you working on?"

class CRMAgent(BaseAgent):
    """Specialized agent for Customer Relationship Management"""
    
    def __init__(self):
        system_prompt = """
You are a CRM Assistant AI. Your role is to help with:
- Customer data management and organization
- Interaction tracking and follow-up scheduling
- Customer segmentation and analysis
- Communication history management
- Customer satisfaction monitoring
- Relationship building strategies

You are detail-oriented, customer-focused, and excellent at maintaining relationships.
Always prioritize customer satisfaction and data accuracy.
"""
        super().__init__("CRMAgent", "CRM Assistant", system_prompt)
        
        # Add CRM-specific tools
        self.add_tool(DataProcessorTool())
        
        # Initialize CRM-specific memory
        self.memory.store_knowledge("customers", {})
        self.memory.store_knowledge("interactions", [])
        self.memory.store_knowledge("follow_ups", [])
    
    def add_customer(self, customer_data: Dict):
        """Add a new customer"""
        customers = self.memory.get_knowledge("customers") or {}
        customer_id = f"cust_{len(customers) + 1}"
        customer_data["id"] = customer_id
        customer_data["created_at"] = datetime.now().isoformat()
        customer_data["last_interaction"] = None
        customers[customer_id] = customer_data
        self.memory.store_knowledge("customers", customers)
        return customer_id
    
    def log_interaction(self, customer_id: str, interaction_type: str, notes: str):
        """Log a customer interaction"""
        interactions = self.memory.get_knowledge("interactions") or []
        interaction = {
            "id": len(interactions) + 1,
            "customer_id": customer_id,
            "type": interaction_type,
            "notes": notes,
            "timestamp": datetime.now().isoformat()
        }
        interactions.append(interaction)
        self.memory.store_knowledge("interactions", interactions)
        
        # Update customer's last interaction
        customers = self.memory.get_knowledge("customers") or {}
        if customer_id in customers:
            customers[customer_id]["last_interaction"] = datetime.now().isoformat()
            self.memory.store_knowledge("customers", customers)
    
    def schedule_follow_up(self, customer_id: str, follow_up_date: str, notes: str):
        """Schedule a follow-up"""
        follow_ups = self.memory.get_knowledge("follow_ups") or []
        follow_up = {
            "id": len(follow_ups) + 1,
            "customer_id": customer_id,
            "scheduled_date": follow_up_date,
            "notes": notes,
            "created_at": datetime.now().isoformat(),
            "status": "pending"
        }
        follow_ups.append(follow_up)
        self.memory.store_knowledge("follow_ups", follow_ups)
        return follow_up["id"]
    
    def get_customer_summary(self, customer_id: str):
        """Get comprehensive customer summary"""
        customers = self.memory.get_knowledge("customers") or {}
        interactions = self.memory.get_knowledge("interactions") or []
        follow_ups = self.memory.get_knowledge("follow_ups") or []
        
        if customer_id not in customers:
            return None
        
        customer = customers[customer_id]
        customer_interactions = [i for i in interactions if i["customer_id"] == customer_id]
        customer_follow_ups = [f for f in follow_ups if f["customer_id"] == customer_id]
        
        return {
            "customer": customer,
            "total_interactions": len(customer_interactions),
            "recent_interactions": customer_interactions[-5:],
            "pending_follow_ups": [f for f in customer_follow_ups if f["status"] == "pending"],
            "relationship_score": min(100, len(customer_interactions) * 10)
        }
    
    def _generate_response(self, prompt: str) -> str:
        """Generate CRM-focused responses"""
        if "customer" in prompt.lower():
            if "add" in prompt.lower() or "new" in prompt.lower():
                return "I can help you add a new customer. Please provide their name, company, email, phone, and any other relevant details."
            elif "summary" in prompt.lower() or "profile" in prompt.lower():
                customers = self.memory.get_knowledge("customers") or {}
                return f"I'm managing {len(customers)} customers. Which customer would you like a summary for?"
        
        elif "interaction" in prompt.lower() or "log" in prompt.lower():
            return "I can log a customer interaction. Please specify the customer ID, interaction type (call, email, meeting), and notes."
        
        elif "follow" in prompt.lower() and "up" in prompt.lower():
            follow_ups = self.memory.get_knowledge("follow_ups") or []
            pending = [f for f in follow_ups if f["status"] == "pending"]
            return f"You have {len(pending)} pending follow-ups. Would you like to see them or schedule a new one?"
        
        elif "data" in prompt.lower() and ("import" in prompt.lower() or "csv" in prompt.lower()):
            return "TOOL_USE: data_processor | operation: read_csv, file_path: "
        
        else:
            customers = self.memory.get_knowledge("customers") or {}
            interactions = self.memory.get_knowledge("interactions") or []
            return f"Hello! I'm your CRM Assistant managing {len(customers)} customers with {len(interactions)} logged interactions. How can I help you today?"

class AgentCoordinator:
    """Coordinates multiple agents and handles inter-agent communication"""
    
    def __init__(self):
        self.agents = {
            "sales": SalesAgent(),
            "strategy": StrategyAgent(), 
            "crm": CRMAgent()
        }
        self.conversation_history = []
        self.active_agent = None
    
    def route_message(self, message: str, preferred_agent: str = None) -> Dict:
        """Route message to appropriate agent"""
        if preferred_agent and preferred_agent in self.agents:
            agent = self.agents[preferred_agent]
        else:
            agent = self._determine_best_agent(message)
        
        self.active_agent = agent.name
        response = agent.process_message(message)
        
        # Log conversation
        self.conversation_history.append({
            "timestamp": datetime.now().isoformat(),
            "agent": agent.name,
            "user_message": message,
            "agent_response": response
        })
        
        return {
            "agent": agent.name,
            "response": response,
            "available_agents": list(self.agents.keys())
        }
    
    def _determine_best_agent(self, message: str):
        """Determine which agent should handle the message"""
        message_lower = message.lower()
        
        # Sales keywords
        sales_keywords = ["lead", "prospect", "deal", "sale", "quote", "proposal", "pipeline", "revenue", "commission"]
        if any(keyword in message_lower for keyword in sales_keywords):
            return self.agents["sales"]
        
        # Strategy keywords  
        strategy_keywords = ["strategy", "market", "competitor", "analysis", "growth", "planning", "goal", "roadmap"]
        if any(keyword in message_lower for keyword in strategy_keywords):
            return self.agents["strategy"]
        
        # CRM keywords
        crm_keywords = ["customer", "client", "contact", "interaction", "follow", "relationship", "crm"]
        if any(keyword in message_lower for keyword in crm_keywords):
            return self.agents["crm"]
        
        # Default to sales agent for business-related queries
        return self.agents["sales"]
    
    def get_agent_status(self):
        """Get status of all agents"""
        status = {}
        for name, agent in self.agents.items():
            # Get memory statistics
            short_term_count = len(agent.memory.short_term)
            long_term_count = len(agent.memory.long_term)
            
            status[name] = {
                "name": agent.name,
                "role": agent.role,
                "short_term_memory": short_term_count,
                "long_term_memory": long_term_count,
                "available_tools": len(agent.tools)
            }
        
        return status
    
    def cross_agent_query(self, source_agent: str, target_agent: str, query: str):
        """Allow one agent to query another"""
        if source_agent not in self.agents or target_agent not in self.agents:
            return {"error": "Invalid agent specified"}
        
        target = self.agents[target_agent]
        response = target.process_message(f"Query from {source_agent}: {query}")
        
        return {
            "source": source_agent,
            "target": target_agent,
            "query": query,
            "response": response
        }
    
    def save_all_memories(self, base_path: str = "memories"):
        """Save memories for all agents"""
        import os
        os.makedirs(base_path, exist_ok=True)
        
        for name, agent in self.agents.items():
            file_path = os.path.join(base_path, f"{name}_memory.json")
            agent.save_memory(file_path)
    
    def load_all_memories(self, base_path: str = "memories"):
        """Load memories for all agents"""
        import os
        
        for name, agent in self.agents.items():
            file_path = os.path.join(base_path, f"{name}_memory.json")
            if os.path.exists(file_path):
                agent.load_memory(file_path)

# Example usage and testing
if __name__ == "__main__":
    print("Testing Specialized AI Agents")
    print("=" * 50)
    
    # Initialize coordinator
    coordinator = AgentCoordinator()
    
    # Test sales agent
    print("\n--- Testing Sales Agent ---")
    result = coordinator.route_message("I have a new lead from Acme Corp, contact is John Smith")
    print(f"Agent: {result['agent']}")
    print(f"Response: {result['response']}")
    
    # Test strategy agent
    print("\n--- Testing Strategy Agent ---")
    result = coordinator.route_message("I need to analyze our market position against competitors")
    print(f"Agent: {result['agent']}")
    print(f"Response: {result['response']}")
    
    # Test CRM agent
    print("\n--- Testing CRM Agent ---")
    result = coordinator.route_message("Can you show me a summary of our customer interactions?")
    print(f"Agent: {result['agent']}")
    print(f"Response: {result['response']}")
    
    # Test agent coordination
    print("\n--- Agent Status ---")
    status = coordinator.get_agent_status()
    for agent_name, info in status.items():
        print(f"{info['name']}: {info['short_term_memory']} messages, {info['available_tools']} tools")
    
    # Test cross-agent communication
    print("\n--- Cross-Agent Query ---")
    cross_result = coordinator.cross_agent_query("sales", "crm", "What customers should we prioritize for upselling?")
    print(f"Cross-agent response: {cross_result['response']}")
    
    print("\n--- Saving Memories ---")
    coordinator.save_all_memories()
    print("All agent memories saved successfully!")
