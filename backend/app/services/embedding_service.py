import asyncio
from typing import List, Optional
import numpy as np
from openai import OpenAI
import google.generativeai as genai
from app.core.config import settings


class EmbeddingService:
    def __init__(self):
        self.openai_client = OpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None
        self.gemini_configured = False
        if settings.GOOGLE_API_KEY:
            genai.configure(api_key=settings.GOOGLE_API_KEY)
            self.gemini_configured = True
    
    async def generate_embedding(
        self,
        text: str,
        model: str = "openai"
    ) -> List[float]:
        """Generate embedding for text asynchronously."""
        loop = asyncio.get_event_loop()
        if model == "openai":
            return await loop.run_in_executor(None, self._generate_openai_embedding, text)
        elif model == "gemini":
            return await loop.run_in_executor(None, self._generate_gemini_embedding, text)
        else:
            raise ValueError(f"Unsupported embedding model: {model}")
    
    def generate_embedding_sync(
        self,
        text: str,
        model: str = "openai"
    ) -> List[float]:
        """Generate embedding for text synchronously."""
        if model == "openai":
            return self._generate_openai_embedding(text)
        elif model == "gemini":
            return self._generate_gemini_embedding(text)
        else:
            raise ValueError(f"Unsupported embedding model: {model}")
    
    def _generate_openai_embedding(self, text: str) -> List[float]:
        """Generate embedding using OpenAI."""
        if not self.openai_client:
            raise ValueError("OpenAI API key not configured")
        
        response = self.openai_client.embeddings.create(
            model="text-embedding-ada-002",
            input=text
        )
        return response.data[0].embedding
    
    def _generate_gemini_embedding(self, text: str) -> List[float]:
        """Generate embedding using Google Gemini."""
        if not self.gemini_configured:
            raise ValueError("Google API key not configured")
        
        model = genai.GenerativeModel('embedding-001')
        result = model.embed_content(text)
        if isinstance(result, dict) and 'embedding' in result:
            return result['embedding']
        elif hasattr(result, 'embedding'):
            return result.embedding
        else:
            # Try alternative format
            return list(result) if hasattr(result, '__iter__') else []

