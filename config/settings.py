import os
from dataclasses import dataclass
from typing import Optional
import yaml

@dataclass
class Settings:
    # LLM Configuration
    LLM_MODEL: str = "gemma:2b"
    LLM_TEMPERATURE: float = 0.7
    LLM_MAX_TOKENS: int = 2000
    LLM_BASE_URL: str = "http://localhost:11434"
    
    # Vector Database
    VECTOR_DB_PATH: str = "./vector_db"
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    
    # Memory
    MEMORY_PATH: str = "./memories"
    MAX_SHORT_TERM_MEMORY: int = 50
    
    # Privacy Settings
    LOCAL_ONLY: bool = True
    ENCRYPT_STORAGE: bool = True
    
    # UI Settings
    STREAMLIT_PORT: int = 8501
    API_PORT: int = 8000

    @classmethod
    def load_from_file(cls, config_path: str = "config/agent_configs.yaml"):
        """Load settings from YAML file"""
        try:
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
            return cls(**config.get('settings', {}))
        except FileNotFoundError:
            return cls()

settings = Settings()
