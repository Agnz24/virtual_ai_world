# agents/base_agent.py
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
import json
import logging
import requests
from datetime import datetime
import uuid
import os
import sys

# Add config to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import settings

class LLMClient:
    """Client for communicating with LLM (Ollama or API-based)"""
    
    def __init__(self, model: str = None, base_url: str = None):
        self.model = model or settings.LLM_MODEL
        self.base_url = base_url or settings.LLM_BASE_URL
        
    def generate(self, prompt: str) -> str:
        """Generate response from LLM"""
        try:
            # Try Ollama first (local)
            if "localhost" in self.base_url:
                return self._ollama_generate(prompt)
            else:
                return self._api_generate(prompt)
        except Exception as e:
            logging.error(f"LLM generation error: {str(e)}")
            return f"I apologize, but I'm having trouble generating a response right now. Error: {str(e)}"
    
    def _ollama_generate(self, prompt: str) -> str:
        """Generate using Ollama local API"""
        try:

            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": settings.LLM_TEMPERATURE,
                    "num_predict": settings.LLM_MAX_TOKENS
                }
            }
            print("📦 Sending payload to Ollama:", payload)

            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            return response.json()["response"]
        except requests.exceptions.ConnectionError:
            return "⚠️ Local LLM not available. Please start Ollama with: 'ollama serve' or switch to API mode."
        except Exception as e:
            return f"Local LLM error: {str(e)}"
    
    def _api_generate(self, prompt: str) -> str:
        """Generate using external API (placeholder for OpenAI, Anthropic, etc.)"""
        # This would implement API calls to external services
        return "API integration not implemented yet. Using local mode recommended."

class Memory:
    """Enhanced memory system for agents"""
    def __init__(self, agent_name: str):
        self.agent_name = agent_name
        self.short_term = []  # Recent conversations
        self.long_term = {}   # Persistent knowledge
        self.context = {}     # Current session context
        self.memory_file = os.path.join(settings.MEMORY_PATH, f"{agent_name}_memory.json")
        
        # Ensure memory directory exists
        os.makedirs(settings.MEMORY_PATH, exist_ok=True)
    
    def add_message(self, role: str, content: str, metadata: Dict = None):
        """Add a message to short-term memory"""
        message = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.now().isoformat(),
            "role": role,
            "content": content,
            "metadata": metadata or {}
        }
        self.short_term.append(message)
        
        # Keep only recent messages
        if len(self.short_term) > settings.MAX_SHORT_TERM_MEMORY:
            self.short_term = self.short_term[-settings.MAX_SHORT_TERM_MEMORY:]
    
    def get_context(self, limit: int = 10) -> List[Dict]:
        """Get recent conversation context"""
        return self.short_term[-limit:]
    
    def store_knowledge(self, key: str, value: Any):
        """Store information in long-term memory"""
        self.long_term[key] = {
            "value": value,
            "timestamp": datetime.now().isoformat(),
            "access_count": self.long_term.get(key, {}).get("access_count", 0) + 1
        }
    
    def get_knowledge(self, key: str) -> Any:
        """Retrieve from long-term memory"""
        if key in self.long_term:
            self.long_term[key]["access_count"] += 1
            self.long_term[key]["last_accessed"] = datetime.now().isoformat()
            return self.long_term[key]["value"]
        return None
    
    def save_to_disk(self):
        """Save memory to disk"""
        try:
            memory_data = {
                "short_term": self.short_term,
                "long_term": self.long_term,
                "context": self.context,
                "saved_at": datetime.now().isoformat()
            }
            with open(self.memory_file, 'w') as f:
                json.dump(memory_data, f, indent=2)
        except Exception as e:
            logging.error(f"Error saving memory for {self.agent_name}: {str(e)}")
    
    def load_from_disk(self):
        """Load memory from disk"""
        try:
            if os.path.exists(self.memory_file):
                with open(self.memory_file, 'r') as f:
                    memory_data = json.load(f)
                
                self.short_term = memory_data.get("short_term", [])
                self.long_term = memory_data.get("long_term", {})
                self.context = memory_data.get("context", {})
                
                logging.info(f"Loaded memory for {self.agent_name}")
        except Exception as e:
            logging.error(f"Error loading memory for {self.agent_name}: {str(e)}")

class Tool:
    """Enhanced base tool interface"""
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.usage_count = 0
    
    @abstractmethod
    def execute(self, params: Dict) -> Dict:
        """Execute the tool with given parameters"""
        pass
    
    def log_usage(self):
        """Log tool usage"""
        self.usage_count += 1

class FileReaderTool(Tool):
    """Enhanced file reading tool"""
    def __init__(self):
        super().__init__("file_reader", "Read contents of files (txt, csv, json)")
    
    def execute(self, params: Dict) -> Dict:
        self.log_usage()
        try:
            file_path = params.get("file_path")
            if not file_path:
                return {"error": "file_path parameter required"}
            
            if not os.path.exists(file_path):
                return {"error": f"File not found: {file_path}"}
            
            file_extension = os.path.splitext(file_path)[1].lower()
            
            if file_extension == '.json':
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = json.load(f)
                return {"success": True, "content": content, "type": "json"}
            
            elif file_extension == '.csv':
                import pandas as pd
                df = pd.read_csv(file_path)
                return {
                    "success": True, 
                    "content": df.to_dict('records'),
                    "summary": f"CSV with {len(df)} rows and {len(df.columns)} columns",
                    "columns": list(df.columns),
                    "type": "csv"
                }
            
            else:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                return {"success": True, "content": content, "type": "text"}
                
        except Exception as e:
            return {"error": str(e)}

class FileWriterTool(Tool):
    """Enhanced file writing tool"""
    def __init__(self):
        super().__init__("file_writer", "Write content to files")
    
    def execute(self, params: Dict) -> Dict:
        self.log_usage()
        try:
            file_path = params.get("file_path")
            content = params.get("content")
            file_type = params.get("type", "text")
            
            if not file_path or content is None:
                return {"error": "file_path and content parameters required"}
            
            # Ensure directory exists
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            if file_type == "json":
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(content, f, indent=2)
            else:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(str(content))
            
            return {"success": True, "message": f"Successfully wrote to {file_path}"}
            
        except Exception as e:
            return {"error": str(e)}

class BaseAgent(ABC):
    """Enhanced base class for all AI agents"""
    
    def __init__(self, name: str, role: str, system_prompt: str):
        self.name = name
        self.role = role
        self.system_prompt = system_prompt
        self.memory = Memory(name)
        self.tools = {}
        self.llm_client = LLMClient()
        self.logger = logging.getLogger(f"Agent.{name}")
        
        # Load existing memory
        self.memory.load_from_disk()
        
        # Add default tools
        self.add_tool(FileReaderTool())
        self.add_tool(FileWriterTool())
        
        self.logger.info(f"Initialized {name} agent")
    
    def add_tool(self, tool: Tool):
        """Add a tool to the agent's toolkit"""
        self.tools[tool.name] = tool
        self.logger.info(f"Added tool: {tool.name}")
    
    def use_tool(self, tool_name: str, params: Dict) -> Dict:
        """Use a specific tool"""
        if tool_name not in self.tools:
            return {"error": f"Tool '{tool_name}' not found"}
        
        try:
            result = self.tools[tool_name].execute(params)
            self.logger.info(f"Used tool {tool_name}: {result.get('success', False)}")
            return result
        except Exception as e:
            error_msg = f"Error using tool {tool_name}: {str(e)}"
            self.logger.error(error_msg)
            return {"error": error_msg}
    
    def get_available_tools(self) -> List[str]:
        """Get list of available tools"""
        return [f"{name}: {tool.description}" for name, tool in self.tools.items()]
    
    def format_context(self, limit: int = 5) -> str:
        """Format conversation context for the LLM"""
        context = self.memory.get_context(limit)
        formatted = []
        
        for msg in context:
            role = msg["role"]
            content = msg["content"][:200] + "..." if len(msg["content"]) > 200 else msg["content"]
            formatted.append(f"{role}: {content}")
        
        return "\n".join(formatted)
    
    def process_message(self, user_message: str, context: Dict = None) -> str:
        """Process a user message and return response"""
        # Store user message in memory
        self.memory.add_message("user", user_message)
        
        # Check if message contains tool usage request
        if self._should_use_tool(user_message):
            tool_response = self._handle_tool_request(user_message)
            if tool_response:
                self.memory.add_message("assistant", tool_response)
                self.memory.save_to_disk()
                return tool_response
        
        # Generate LLM response
        response = self._generate_response(user_message)
        
        # Store response in memory
        self.memory.add_message("assistant", response)
        self.memory.save_to_disk()
        
        return response
    
    def _should_use_tool(self, message: str) -> bool:
        """Determine if message requires tool usage"""
        tool_keywords = {
            "read file": "file_reader",
            "open file": "file_reader", 
            "analyze file": "file_reader",
            "write file": "file_writer",
            "save file": "file_writer",
            "create file": "file_writer"
        }
        
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in tool_keywords)
    
    def _handle_tool_request(self, message: str) -> Optional[str]:
        """Handle direct tool requests"""
        message_lower = message.lower()
        
        if "read" in message_lower or "open" in message_lower or "analyze" in message_lower:
            # Extract file path from message
            words = message.split()
            for i, word in enumerate(words):
                if word.lower() in ["file", "csv", "json", "txt"] and i > 0:
                    potential_path = words[i-1]
                    if "." in potential_path:
                        result = self.use_tool("file_reader", {"file_path": potential_path})
                        if result.get("success"):
                            return f"Successfully read file. Content: {str(result.get('content', ''))[:500]}..."
                        else:
                            return f"Error reading file: {result.get('error')}"
        
        return None
    
    def _generate_response(self, user_message: str) -> str:
        """Generate response using LLM"""
        # Format the complete prompt
        conversation_context = self.format_context()
        available_tools = "\n".join(self.get_available_tools())
        
        full_prompt = f"""{self.system_prompt}

Available Tools:
{available_tools}

Recent Conversation:
{conversation_context}

Current User Message: {user_message}

Instructions: Respond helpfully and professionally. If you need to use a tool, mention it clearly in your response.

Response:"""
        
        return self.llm_client.generate(full_prompt)
    
    def get_stats(self) -> Dict:
        """Get agent statistics"""
        return {
            "name": self.name,
            "role": self.role,
            "short_term_memory_count": len(self.memory.short_term),
            "long_term_memory_count": len(self.memory.long_term),
            "tools_count": len(self.tools),
            "tools": list(self.tools.keys())
        }

# Test the enhanced system
if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(level=logging.INFO)
    
    class TestAgent(BaseAgent):
        def __init__(self):
            super().__init__(
                "TestAgent", 
                "Test Assistant",
                "You are a helpful test assistant."
            )
    
    # Test the agent
    agent = TestAgent()
    print("Testing Enhanced Agent Framework:")
    print("=" * 40)
    
    response = agent.process_message("Hello, who are you?")
    print(f"Response: {response}")
    
    # Test tool usage
    response = agent.process_message("Can you read the requirements.txt file?")
    print(f"Tool Response: {response}")
    
    print(f"\nAgent Stats: {agent.get_stats()}")
