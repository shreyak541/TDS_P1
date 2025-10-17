import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Application configuration."""
    
    SECRET_KEY = os.getenv('SECRET_KEY', 'default_secret_for_development')
    GITHUB_TOKEN = os.getenv('GITHUB_TOKEN')
    GITHUB_USERNAME = os.getenv('GITHUB_USERNAME')
    LLM_API_KEY = os.getenv('LLM_API_KEY')
    LLM_MODEL = os.getenv('LLM_MODEL', 'microsoft/DialoGPT-medium')
    LLM_PROVIDER = os.getenv('LLM_PROVIDER', 'huggingface')
    PORT = int(os.getenv('PORT', 8000))
    DEBUG = os.getenv('DEBUG', 'false').lower() == 'true'
    EVALUATION_BASE_URL = os.getenv('EVALUATION_BASE_URL')
    
    @classmethod
    def validate(cls):
        """Validate that required configuration is present."""
        required_vars = ['GITHUB_TOKEN', 'GITHUB_USERNAME', 'LLM_API_KEY']
        missing = [var for var in required_vars if not getattr(cls, var)]
        
        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")
        
        return True