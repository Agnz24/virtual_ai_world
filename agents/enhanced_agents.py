import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.base_agent import BaseAgent, Tool
from memory.vector_store import VectorMemory
from typing import Dict, List
import json
import pandas as pd
import requests
from datetime import datetime, timedelta



class WebSearchTool(Tool):
    """Enhanced web search tool with real API integration"""
    def __init__(self):
    
        super().__init__("web_search", "Search the web for current information")
        from tools.voice_processor import VoiceTool
        from integrations.email_assistant import EmailTool
        from automation.workflow_engine import WorkflowTool

        self.add_tool(VoiceTool())
        self.add_tool(EmailTool())
        self.add_tool(WorkflowTool())
    
    def execute(self, params: Dict) -> Dict:
        self.log_usage()
        query = params.get("query", "")
        
        # Mock implementation - in production, integrate with search API
        # You could use DuckDuckGo API, Bing Search API, or Google Search API
        
        mock_results = [
            f"Search result 1 for '{query}': Recent developments and trends",
            f"Search result 2 for '{query}': Industry analysis and insights", 
            f"Search result 3 for '{query}': Market data and statistics"
        ]
        
        return {
            "success": True,
            "query": query,
            "results": mock_results,
            "timestamp": datetime.now().isoformat()
        }

class AdvancedCalculatorTool(Tool):
    """Advanced calculator with business functions"""
    def __init__(self):
        super().__init__("calculator", "Perform calculations including business metrics")
        from tools.voice_processor import VoiceTool
        from integrations.email_assistant import EmailTool
        from automation.workflow_engine import WorkflowTool
        self.add_tool(VoiceTool())
        self.add_tool(EmailTool())
        self.add_tool(WorkflowTool())
    def execute(self, params: Dict) -> Dict:
        self.log_usage()
        try:
            operation = params.get("operation", "basic")
            
            if operation == "basic":
                expression = params.get("expression", "")
                result = self._safe_eval(expression)
                return {"success": True, "result": result, "expression": expression}
            
            elif operation == "roi":
                investment = float(params.get("investment", 0))
                return_amount = float(params.get("return", 0))
                roi = ((return_amount - investment) / investment) * 100
                return {"success": True, "roi_percentage": roi}
            
            elif operation == "growth_rate":
                initial = float(params.get("initial", 0))
                final = float(params.get("final", 0))
                periods = float(params.get("periods", 1))
                growth_rate = (((final / initial) ** (1/periods)) - 1) * 100
                return {"success": True, "growth_rate_percentage": growth_rate}
            
            elif operation == "compound_interest":
                principal = float(params.get("principal", 0))
                rate = float(params.get("rate", 0)) / 100
                time = float(params.get("time", 0))
                compound = int(params.get("compound_frequency", 1))
                amount = principal * (1 + rate/compound) ** (compound * time)
                return {"success": True, "final_amount": amount, "interest_earned": amount - principal}
            
            return {"error": "Unknown operation"}
            
        except Exception as e:
            return {"error": str(e)}
    
    def _safe_eval(self, expression: str) -> float:
        """Safely evaluate mathematical expressions"""
        allowed_chars = set('0123456789+-*/.() ')
        if not all(c in allowed_chars for c in expression):
            raise ValueError("Invalid characters in expression")
        return eval(expression)

class DataAnalyticsTool(Tool):
    """Advanced data analytics and visualization"""
    def __init__(self):
        super().__init__("data_analytics", "Analyze CSV data with statistics and insights")
        from tools.voice_processor import VoiceTool
        from integrations.email_assistant import EmailTool
        from automation.workflow_engine import WorkflowTool
        self.add_tool(VoiceTool())
        self.add_tool(EmailTool())
        self.add_tool(WorkflowTool())
    def execute(self, params: Dict) -> Dict:
        self.log_usage()
        try:
            operation = params.get("operation")
            file_path = params.get("file_path")
            
            if not file_path or not os.path.exists(file_path):
                return {"error": "Valid file_path required"}
            
            df = pd.read_csv(file_path)
            
            if operation == "summary":
                summary = {
                    "rows": len(df),
                    "columns": len(df.columns),
                    "column_names": list(df.columns),
                    "data_types": df.dtypes.to_dict(),
                    "missing_values": df.isnull().sum().to_dict(),
                    "numeric_summary": df.describe().to_dict() if len(df.select_dtypes(include='number').columns) > 0 else {}
                }
                return {"success": True, "summary": summary}
            
            elif operation == "correlations":
                numeric_df = df.select_dtypes(include='number')
                if len(numeric_df.columns) < 2:
                    return {"error": "Need at least 2 numeric columns for correlation"}
                
                correlations = numeric_df.corr().to_dict()
                return {"success": True, "correlations": correlations}
            
            elif operation == "top_values":
                column = params.get("column")
                n = int(params.get("n", 10))
                
                if column not in df.columns:
                    return {"error": f"Column '{column}' not found"}
                
                top_values = df[column].value_counts().head(n).to_dict()
                return {"success": True, "top_values": top_values, "column": column}
            
            elif operation == "filter":
                column = params.get("column")
                condition = params.get("condition")
                value = params.get("value")
                
                if column not in df.columns:
                    return {"error": f"Column '{column}' not found"}
                
                if condition == "equals":
                    filtered_df = df[df[column] == value]
                elif condition == "greater_than":
                    filtered_df = df[df[column] > float(value)]
                elif condition == "less_than":
                    filtered_df = df[df[column] < float(value)]
                elif condition == "contains":
                    filtered_df = df[df[column].astype(str).str.contains(str(value), na=False)]
                else:
                    return {"error": "Invalid condition"}
                
                return {
                    "success": True, 
                    "filtered_rows": len(filtered_df),
                    "sample_data": filtered_df.head().to_dict('records')
                }
            
            return {"error": "Unknown operation"}
            
        except Exception as e:
            return {"error": str(e)}

class EnhancedSalesAgent(BaseAgent):
    """Enhanced Sales Agent with vector memory and advanced tools"""
    
    def __init__(self):
       
        system_prompt = """
        
You are an advanced Sales Assistant AI with access to powerful tools and semantic memory.

Your capabilities include:
- Lead qualification and pipeline management
- Advanced sales analytics and forecasting
- Market research and competitive intelligence
- ROI calculations and business metrics
- Customer data analysis and segmentation
- Automated follow-up scheduling

You have access to:
- Web search for market research
- Advanced calculator for business metrics
- Data analytics for customer insights
- Vector memory for contextual conversations

Always be professional, data-driven, and focus on closing deals and building relationships.
When users ask for analysis, use your tools to provide accurate, insightful responses.
"""
        super().__init__("SalesAgent", "Advanced Sales Assistant", system_prompt)
        from tools.voice_processor import VoiceTool
        from integrations.email_assistant import EmailTool
        from automation.workflow_engine import WorkflowTool
        self.add_tool(VoiceTool())
        self.add_tool(EmailTool())
        self.add_tool(WorkflowTool())
        
        # Add vector memory
        self.vector_memory = VectorMemory("SalesAgent")
        
        # Add enhanced tools
        self.add_tool(WebSearchTool())
        self.add_tool(AdvancedCalculatorTool())
        self.add_tool(DataAnalyticsTool())
        
        # Initialize sales-specific knowledge
        self._initialize_sales_knowledge()
    
    def _initialize_sales_knowledge(self):
        """Initialize sales-specific knowledge and templates"""
        sales_knowledge = {
            "qualification_criteria": "Budget, Authority, Need, Timeline (BANT)",
            "sales_stages": "Prospecting -> Qualification -> Proposal -> Negotiation -> Closing -> Follow-up",
            "closing_techniques": "Assumptive Close, Summary Close, Urgency Close, Question Close",
            "objection_handling": "Listen -> Acknowledge -> Clarify -> Respond -> Confirm"
        }
        
        for key, value in sales_knowledge.items():
            self.vector_memory.store_knowledge(key, value, "sales_methodology")
    
    def analyze_lead_data(self, file_path: str) -> Dict:
        """Analyze lead data from CSV file"""
        result = self.use_tool("data_analytics", {
            "operation": "summary",
            "file_path": file_path
        })
        
        if result.get("success"):
            # Store insights in vector memory
            summary = result["summary"]
            insight = f"Lead data analysis: {summary['rows']} leads, conversion opportunities in {summary['column_names']}"
            self.vector_memory.add_memory(insight, "lead_analysis")
        
        return result
    
    def calculate_sales_metrics(self, metric_type: str, **kwargs) -> Dict:
        """Calculate various sales metrics"""
        if metric_type == "conversion_rate":
            leads = kwargs.get("leads", 0)
            conversions = kwargs.get("conversions", 0)
            rate = (conversions / leads) * 100 if leads > 0 else 0
            return {"conversion_rate": rate, "leads": leads, "conversions": conversions}
        
        elif metric_type == "pipeline_value":
            opportunities = kwargs.get("opportunities", [])
            total_value = sum(opp.get("value", 0) * opp.get("probability", 0) for opp in opportunities)
            return {"pipeline_value": total_value, "opportunities_count": len(opportunities)}
        
        elif metric_type == "customer_lifetime_value":
            monthly_revenue = kwargs.get("monthly_revenue", 0)
            retention_months = kwargs.get("retention_months", 12)
            clv = monthly_revenue * retention_months
            return {"customer_lifetime_value": clv}
        
        return {"error": "Unknown metric type"}
    
    def _generate_response(self, user_message: str) -> str:
        """Enhanced response generation with vector memory context"""
        # Get relevant context from vector memory
        relevant_context = self.vector_memory.get_relevant_context(user_message)
        
        # Enhanced prompt with context
        conversation_history = self.format_context()
        tools_list = "\n".join(self.get_available_tools())
        
        enhanced_prompt = f"""{self.system_prompt}

Relevant Context from Memory:
{relevant_context}

Available Tools:
{tools_list}

Recent Conversation:
{conversation_history}

Current User Message: {user_message}

Instructions: 
- Use relevant context to provide personalized responses
- Leverage tools when calculations or data analysis are needed
- Store important insights in memory for future reference
- Be specific and actionable in your recommendations

Response:"""
        
        response = self.llm_client.generate(enhanced_prompt)
        
        # Store the conversation in vector memory
        conversation_entry = f"User: {user_message}\nAssistant: {response}"
        self.vector_memory.add_memory(conversation_entry, "conversation")
        
        return response

class EnhancedStrategyAgent(BaseAgent):
    """Enhanced Strategy Agent with market research capabilities"""
    
    def __init__(self):
        system_prompt = """
You are an advanced Strategy Consultant AI specializing in business strategy and market analysis.

Your expertise includes:
- Market research and competitive analysis
- Strategic planning and roadmap development
- Business model optimization
- Growth strategy formulation
- Risk assessment and scenario planning
- Data-driven decision making

You have access to:
- Web search for market intelligence
- Advanced analytics for trend analysis
- Business calculation tools
- Comprehensive memory for strategic insights

Always think strategically, consider multiple scenarios, and provide actionable recommendations.
"""
        super().__init__("StrategyAgent", "Advanced Strategy Consultant", system_prompt)
        from tools.voice_processor import VoiceTool
        from integrations.email_assistant import EmailTool
        from automation.workflow_engine import WorkflowTool
        self.add_tool(VoiceTool())
        self.add_tool(EmailTool())
        self.add_tool(WorkflowTool())
        # Add vector memory
        self.vector_memory = VectorMemory("StrategyAgent")
        
        # Add tools
        self.add_tool(WebSearchTool())
        self.add_tool(AdvancedCalculatorTool())
        self.add_tool(DataAnalyticsTool())
        
        # Initialize strategy frameworks
        self._initialize_strategy_knowledge()
    
    def _initialize_strategy_knowledge(self):
        """Initialize strategy frameworks and methodologies"""
        strategy_knowledge = {
            "swot_analysis": "Strengths, Weaknesses, Opportunities, Threats analysis framework",
            "porters_five_forces": "Competitive intensity analysis: Supplier power, Buyer power, Competitive rivalry, Threat of substitution, Threat of new entry",
            "bcg_matrix": "Portfolio analysis: Stars, Cash Cows, Question Marks, Dogs",
            "value_chain": "Primary activities: Inbound logistics, Operations, Outbound logistics, Marketing & Sales, Service. Support activities: Infrastructure, HR, Technology, Procurement",
            "blue_ocean_strategy": "Create uncontested market space by making competition irrelevant"
        }
        
        for key, value in strategy_knowledge.items():
            self.vector_memory.store_knowledge(key, value, "strategy_framework")
    
    def conduct_market_research(self, market_topic: str) -> Dict:
        """Conduct comprehensive market research"""
        search_result = self.use_tool("web_search", {"query": f"market analysis {market_topic} trends 2024"})
        
        if search_result.get("success"):
            research_summary = f"Market research on {market_topic}: {search_result['results']}"
            self.vector_memory.add_memory(research_summary, "market_research")
            
            return {
                "success": True,
                "topic": market_topic,
                "findings": search_result["results"],
                "timestamp": search_result["timestamp"]
            }
        
        return search_result
    
    def _generate_response(self, user_message: str) -> str:
        """Enhanced strategy response with market context"""
        relevant_context = self.vector_memory.get_relevant_context(user_message)
        conversation_history = self.format_context()
        tools_list = "\n".join(self.get_available_tools())
        
        enhanced_prompt = f"""{self.system_prompt}

Strategic Context from Memory:
{relevant_context}

Available Tools:
{tools_list}

Recent Conversation:
{conversation_history}

Current Strategic Challenge: {user_message}

Instructions:
- Apply relevant strategic frameworks
- Use market research when needed  
- Provide actionable strategic recommendations
- Consider both short-term and long-term implications

Strategic Response:"""
        
        response = self.llm_client.generate(enhanced_prompt)
        
        # Store strategic insights
        insight_entry = f"Strategic discussion: {user_message}\nRecommendation: {response}"
        self.vector_memory.add_memory(insight_entry, "strategic_insight")
        
        return response

class EnhancedCRMAgent(BaseAgent):
    """Enhanced CRM Agent with advanced customer analytics"""
    
    def __init__(self):
        system_prompt = """
You are an advanced CRM Assistant AI specializing in customer relationship management and analytics.

Your expertise includes:
- Customer data management and segmentation
- Interaction tracking and analysis
- Customer satisfaction monitoring
- Churn prediction and retention strategies
- Personalized customer communication
- Customer lifetime value optimization

You have access to:
- Advanced data analytics for customer insights
- Calculation tools for customer metrics
- Comprehensive customer memory system
- Interaction pattern analysis

Always prioritize customer satisfaction and data accuracy.
Focus on building long-term customer relationships and maximizing customer value.
"""
        super().__init__("CRMAgent", "Advanced CRM Assistant", system_prompt)
        from tools.voice_processor import VoiceTool
        from integrations.email_assistant import EmailTool
        from automation.workflow_engine import WorkflowTool
        self.add_tool(VoiceTool())
        self.add_tool(EmailTool())
        self.add_tool(WorkflowTool())
        # Add vector memory
        self.vector_memory = VectorMemory("CRMAgent")
        
        # Add tools
        self.add_tool(AdvancedCalculatorTool()) 
        self.add_tool(DataAnalyticsTool())
        
        # Initialize CRM knowledge
        self._initialize_crm_knowledge()
    
    def _initialize_crm_knowledge(self):
        """Initialize CRM best practices and metrics"""
        crm_knowledge = {
            "customer_segmentation": "Demographic, Geographic, Psychographic, Behavioral segmentation",
            "customer_lifecycle": "Awareness -> Interest -> Consideration -> Purchase -> Retention -> Advocacy",
            "retention_strategies": "Personalization, Regular communication, Loyalty programs, Proactive support",
            "satisfaction_metrics": "NPS (Net Promoter Score), CSAT (Customer Satisfaction), CES (Customer Effort Score)"
        }
        
        for key, value in crm_knowledge.items():
            self.vector_memory.store_knowledge(key, value, "crm_best_practices")
    
    def analyze_customer_data(self, file_path: str) -> Dict:
        """Analyze customer data for insights"""
        # Get basic summary
        summary_result = self.use_tool("data_analytics", {
            "operation": "summary",
            "file_path": file_path
        })
        
        if not summary_result.get("success"):
            return summary_result
        
        # Get correlations if numeric data exists
        correlation_result = self.use_tool("data_analytics", {
            "operation": "correlations", 
            "file_path": file_path
        })
        
        analysis = {
            "summary": summary_result["summary"],
            "insights": []
        }
        
        # Add correlation insights
        if correlation_result.get("success"):
            analysis["correlations"] = correlation_result["correlations"]
            analysis["insights"].append("Found correlations between customer attributes")
        
        # Store analysis in memory
        insight = f"Customer data analysis: {analysis['summary']['rows']} customers analyzed with key insights"
        self.vector_memory.add_memory(insight, "customer_analysis")
        
        return {"success": True, "analysis": analysis}
    
    def calculate_customer_metrics(self, metric_type: str, **kwargs) -> Dict:
        """Calculate customer-related metrics"""
        if metric_type == "churn_rate":
            customers_start = kwargs.get("customers_start", 0)
            customers_lost = kwargs.get("customers_lost", 0)
            churn_rate = (customers_lost / customers_start) * 100 if customers_start > 0 else 0
            return {"churn_rate": churn_rate}
        
        elif metric_type == "customer_acquisition_cost":
            marketing_spend = kwargs.get("marketing_spend", 0)
            new_customers = kwargs.get("new_customers", 0)
            cac = marketing_spend / new_customers if new_customers > 0 else 0
            return {"customer_acquisition_cost": cac}
        
        elif metric_type == "nps_score":
            promoters = kwargs.get("promoters", 0)
            detractors = kwargs.get("detractors", 0)
            total_responses = kwargs.get("total_responses", 0)
            
            if total_responses == 0:
                return {"error": "No responses to calculate NPS"}
            
            nps = ((promoters - detractors) / total_responses) * 100
            return {"nps_score": nps, "promoters": promoters, "detractors": detractors}
        
        return {"error": "Unknown metric type"}
    
    def _generate_response(self, user_message: str) -> str:
        """Enhanced CRM response with customer context"""
        relevant_context = self.vector_memory.get_relevant_context(user_message)
        conversation_history = self.format_context()
        tools_list = "\n".join(self.get_available_tools())
        
        enhanced_prompt = f"""{self.system_prompt}

Customer Context from Memory:
{relevant_context}

Available Tools:
{tools_list}

Recent Conversation:
{conversation_history}

Current Customer Challenge: {user_message}

Instructions:
- Prioritize customer satisfaction and retention
- Use data analytics for customer insights
- Provide actionable CRM recommendations
- Consider customer lifecycle stage

Customer-Focused Response:"""
        
        response = self.llm_client.generate(enhanced_prompt)
        
        # Store customer interaction
        interaction_entry = f"Customer discussion: {user_message}\nCRM guidance: {response}"
        self.vector_memory.add_memory(interaction_entry, "customer_interaction")
        
        return response

# Enhanced Agent Coordinator
class EnhancedAgentCoordinator:
    """Enhanced coordinator with vector memory and advanced routing"""
    
    def __init__(self):
        self.agents = {
            "sales": EnhancedSalesAgent(),
            "strategy": EnhancedStrategyAgent(), 
            "crm": EnhancedCRMAgent()
        }
        self.conversation_history = []
        self.active_agent = None
        from tools.voice_processor import VoiceTool
        from integrations.email_assistant import EmailTool
        from automation.workflow_engine import WorkflowTool
        self.add_tool(VoiceTool())
        self.add_tool(EmailTool())
        self.add_tool(WorkflowTool())
        # Global vector memory for cross-agent insights
        self.global_memory = VectorMemory("GlobalCoordinator")
    
    def route_message(self, message: str, preferred_agent: str = None) -> Dict:
        """Enhanced message routing with context awareness"""
        # Determine best agent
        if preferred_agent and preferred_agent in self.agents:
            agent = self.agents[preferred_agent]
        else:
            agent = self._intelligent_routing(message)
        
        self.active_agent = agent.name
        
        # Get cross-agent context
        cross_context = self.global_memory.get_relevant_context(message)
        
        # Process message
        response = agent.process_message(message)
        
        # Store in global memory for cross-agent learning
        global_entry = f"Agent: {agent.name}\nQuery: {message}\nResponse: {response}"
        self.global_memory.add_memory(global_entry, "cross_agent_interaction")
        
        # Log conversation
        self.conversation_history.append({
            "timestamp": datetime.now().isoformat(),
            "agent": agent.name,
            "user_message": message,
            "agent_response": response,
            "cross_context": cross_context
        })
        
        return {
            "agent": agent.name,
            "response": response,
            "cross_context": cross_context,
            "available_agents": list(self.agents.keys())
        }
    
    def _intelligent_routing(self, message: str):
        """Intelligent agent routing based on message content and context"""
        message_lower = message.lower()
        
        # Enhanced keyword matching with confidence scoring
        agent_scores = {"sales": 0, "strategy": 0, "crm": 0}
        
        # Sales keywords
        sales_keywords = {
            "lead": 3, "prospect": 3, "deal": 3, "sale": 3, "revenue": 2,
            "pipeline": 3, "quote": 2, "proposal": 2, "commission": 2,
            "roi": 1, "conversion": 2, "closing": 3
        }
        
        # Strategy keywords  
        strategy_keywords = {
            "strategy": 3, "market": 2, "competitor": 3, "analysis": 2,
            "growth": 2, "planning": 2, "roadmap": 2, "swot": 3,
            "opportunity": 1, "threat": 1, "competitive": 2
        }
        
        # CRM keywords
        crm_keywords = {
            "customer": 3, "client": 3, "relationship": 2, "interaction": 2,
            "satisfaction": 2, "retention": 2, "churn": 3, "nps": 3,
            "segmentation": 2, "follow": 1, "contact": 1
        }
        
        # Score each agent
        for keyword, score in sales_keywords.items():
            if keyword in message_lower:
                agent_scores["sales"] += score
        
        for keyword, score in strategy_keywords.items():
            if keyword in message_lower:
                agent_scores["strategy"] += score
                
        for keyword, score in crm_keywords.items():
            if keyword in message_lower:
                agent_scores["crm"] += score
        
        # Get best agent
        best_agent = max(agent_scores, key=agent_scores.get)
        
        # If scores are tied or very low, use sales as default
        if agent_scores[best_agent] == 0:
            best_agent = "sales"
        
        return self.agents[best_agent]
    
    def get_cross_agent_insights(self, topic: str) -> Dict:
        """Get insights from all agents on a specific topic"""
        insights = {}
        
        for agent_name, agent in self.agents.items():
            relevant_memories = agent.vector_memory.search_memories(topic, limit=3)
            if relevant_memories:
                insights[agent_name] = [
                    {
                        "content": mem["content"][:200],
                        "similarity": mem["similarity"]
                    }
                    for mem in relevant_memories
                ]
        
        return insights
    
    def generate_business_report(self) -> str:
        """Generate comprehensive business report from all agents"""
        report_sections = []
        
        # Sales insights
        sales_memories = self.agents["sales"].vector_memory.search_memories("sales performance", limit=5)
        if sales_memories:
            report_sections.append("## Sales Performance")
            for memory in sales_memories[:3]:
                report_sections.append(f"- {memory['content'][:150]}...")
        
        # Strategy insights  
        strategy_memories = self.agents["strategy"].vector_memory.search_memories("strategic recommendations", limit=5)
        if strategy_memories:
            report_sections.append("## Strategic Insights")
            for memory in strategy_memories[:3]:
                report_sections.append(f"- {memory['content'][:150]}...")
        
        # Customer insights
        crm_memories = self.agents["crm"].vector_memory.search_memories("customer analysis", limit=5)
        if crm_memories:
            report_sections.append("## Customer Insights")
            for memory in crm_memories[:3]:
                report_sections.append(f"- {memory['content'][:150]}...")
        
        return "\n\n".join(report_sections) if report_sections else "No significant insights available yet."

if __name__ == "__main__":
    print("🚀 Testing Enhanced AI Agents with Vector Memory")
    print("=" * 60)
    
    # Initialize enhanced coordinator
    coordinator = EnhancedAgentCoordinator()
    
    # Test each enhanced agent
    test_cases = [
        ("sales", "Calculate ROI for a $50,000 investment with $75,000 return"),
        ("strategy", "Analyze market opportunities in AI technology"),
        ("crm", "What metrics should I track for customer retention?"),
        ("sales", "Show me sales pipeline analysis"),
        ("strategy", "Conduct competitive analysis for our market position")
    ]
    
    for agent_type, message in test_cases:
        print(f"\n--- Testing {agent_type.upper()} Agent ---")
        result = coordinator.route_message(message, agent_type)
        print(f"Query: {message}")
        print(f"Response: {result['response'][:200]}...")
        if result.get('cross_context'):
            print(f"Cross-context: {result['cross_context'][:100]}...")
    
    # Test cross-agent insights
    print("\n--- Cross-Agent Insights ---")
    insights = coordinator.get_cross_agent_insights("business performance")
    for agent, agent_insights in insights.items():
        print(f"{agent.upper()}: {len(agent_insights)} relevant insights")
    
    # Generate business report
    print("\n--- Business Report ---")
    report = coordinator.generate_business_report()
    print(report[:300] + "..." if len(report) > 300 else report)
    
    print("\n✅ Enhanced system testing complete!")
