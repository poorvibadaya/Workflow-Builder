from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str
    
    # OpenAI
    OPENAI_API_KEY: Optional[str] = None
    
    # Google Gemini
    GOOGLE_API_KEY: Optional[str] = None
    
    # SerpAPI
    SERPAPI_API_KEY: Optional[str] = None
    
    # Brave Search
    BRAVE_API_KEY: Optional[str] = None
    
    # ChromaDB
    CHROMA_PERSIST_DIRECTORY: str = "./chroma_db"
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

