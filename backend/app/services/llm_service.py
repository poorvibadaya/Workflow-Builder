from typing import Optional, Dict, List
from openai import OpenAI
import google.generativeai as genai
from app.core.config import settings


class LLMService:
    def __init__(self):
        self.openai_client = OpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None
        if settings.GOOGLE_API_KEY:
            genai.configure(api_key=settings.GOOGLE_API_KEY)
    
    async def generate_response(
        self,
        query: str,
        context: Optional[str] = None,
        prompt: Optional[str] = None,
        model: str = "openai",
        model_name: str = "gpt-3.5-turbo",
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> str:
        """Generate response using LLM."""
        if model == "openai":
            return await self._generate_openai_response(
                query, context, prompt, model_name, temperature, max_tokens
            )
        elif model == "gemini":
            return await self._generate_gemini_response(
                query, context, prompt, temperature, max_tokens
            )
        else:
            raise ValueError(f"Unsupported LLM model: {model}")
    
    async def _generate_openai_response(
        self,
        query: str,
        context: Optional[str],
        prompt: Optional[str],
        model_name: str,
        temperature: float,
        max_tokens: int
    ) -> str:
        """Generate response using OpenAI."""
        if not self.openai_client:
            raise ValueError("OpenAI API key not configured")
        
        # Build messages
        messages = []
        
        if prompt:
            messages.append({"role": "system", "content": prompt})
        elif context:
            messages.append({
                "role": "system",
                "content": f"You are a helpful assistant. Use the following context to answer questions:\n\n{context}"
            })
        else:
            messages.append({
                "role": "system",
                "content": "You are a helpful assistant."
            })
        
        messages.append({"role": "user", "content": query})
        
        response = self.openai_client.chat.completions.create(
            model=model_name,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        return response.choices[0].message.content
    
    async def _generate_gemini_response(
        self,
        query: str,
        context: Optional[str],
        prompt: Optional[str],
        temperature: float,
        max_tokens: int
    ) -> str:
        """Generate response using Google Gemini."""
        if not settings.GOOGLE_API_KEY:
            raise ValueError("Google API key not configured")
        
        model = genai.GenerativeModel('gemini-pro')
        
        # Build prompt
        full_prompt = ""
        if prompt:
            full_prompt = f"{prompt}\n\n"
        elif context:
            full_prompt = f"Use the following context to answer questions:\n\n{context}\n\n"
        
        full_prompt += f"Question: {query}\n\nAnswer:"
        
        response = model.generate_content(
            full_prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=temperature,
                max_output_tokens=max_tokens
            )
        )
        
        return response.text

