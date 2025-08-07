import chromadb
from chromadb.config import Settings as ChromaSettings
import uuid
from typing import List, Dict, Any
import logging
from sentence_transformers import SentenceTransformer
import os

class VectorMemory:
    """Enhanced memory system using vector database for semantic search"""
    
    def __init__(self, agent_name: str, collection_name: str = None):
        self.agent_name = agent_name
        self.collection_name = collection_name or f"{agent_name}_memory"
        
        # Initialize ChromaDB
        self.client = chromadb.PersistentClient(
            path="./vector_db",
            settings=ChromaSettings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Initialize embedding model
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Get or create collection
        try:
            self.collection = self.client.get_collection(self.collection_name)
        except:
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"agent": agent_name}
            )
        
        self.logger = logging.getLogger(f"VectorMemory.{agent_name}")
    
    def add_memory(self, content: str, memory_type: str = "conversation", metadata: Dict = None):
        """Add a memory with semantic embedding"""
        try:
            # Generate embedding
            embedding = self.embedding_model.encode([content])[0].tolist()
            
            # Prepare metadata
            full_metadata = {
                "type": memory_type,
                "agent": self.agent_name,
                "timestamp": str(uuid.uuid4()),
                **(metadata or {})
            }
            
            # Add to collection
            self.collection.add(
                embeddings=[embedding],
                documents=[content],
                metadatas=[full_metadata],
                ids=[str(uuid.uuid4())]
            )
            
            self.logger.info(f"Added memory: {content[:50]}...")
            
        except Exception as e:
            self.logger.error(f"Error adding memory: {str(e)}")
    
    def search_memories(self, query: str, limit: int = 5, memory_type: str = None) -> List[Dict]:
        """Search for relevant memories using semantic similarity"""
        try:
            # Generate query embedding
            query_embedding = self.embedding_model.encode([query])[0].tolist()
            
            # Build where clause
            where_clause = {"agent": self.agent_name}
            if memory_type:
                where_clause["type"] = memory_type
            
            # Search
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=limit,
                where=where_clause
            )
            
            # Format results
            memories = []
            for i in range(len(results['documents'][0])):
                memories.append({
                    "content": results['documents'][0][i],
                    "metadata": results['metadatas'][0][i],
                    "similarity": 1 - results['distances'][0][i] if results['distances'][0] else 1.0
                })
            
            return memories
            
        except Exception as e:
            self.logger.error(f"Error searching memories: {str(e)}")
            return []
    
    def get_relevant_context(self, current_message: str, limit: int = 3) -> str:
        """Get relevant context for current conversation"""
        memories = self.search_memories(current_message, limit)
        
        if not memories:
            return ""
        
        context_parts = []
        for memory in memories:
            if memory['similarity'] > 0.7:  # Only include highly relevant memories
                context_parts.append(f"Relevant memory: {memory['content']}")
        
        return "\n".join(context_parts)
    
    def store_knowledge(self, key: str, value: str, category: str = "knowledge"):
        """Store structured knowledge"""
        content = f"{key}: {value}"
        self.add_memory(content, "knowledge", {"key": key, "category": category})
    
    def get_knowledge(self, key: str) -> str:
        """Retrieve knowledge by key"""
        memories = self.search_memories(key, limit=1, memory_type="knowledge")
        
        for memory in memories:
            if memory['metadata'].get('key') == key:
                return memory['content'].split(': ', 1)[1] if ': ' in memory['content'] else memory['content']
        
        return None
