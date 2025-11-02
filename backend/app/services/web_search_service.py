from typing import List, Dict, Optional
import requests
from app.core.config import settings

# SerpAPI - try importing, but make it optional
try:
    from serpapi.google_search import GoogleSearch
except ImportError:
    try:
        from serpapi import GoogleSearch
    except ImportError:
        GoogleSearch = None


class WebSearchService:
    def __init__(self):
        self.serpapi_key = settings.SERPAPI_API_KEY
        self.brave_key = settings.BRAVE_API_KEY
    
    async def search(
        self,
        query: str,
        provider: str = "serpapi",
        num_results: int = 5
    ) -> List[Dict]:
        """Search the web for information."""
        if provider == "serpapi":
            return await self._search_serpapi(query, num_results)
        elif provider == "brave":
            return await self._search_brave(query, num_results)
        else:
            raise ValueError(f"Unsupported search provider: {provider}")
    
    async def _search_serpapi(self, query: str, num_results: int) -> List[Dict]:
        """Search using SerpAPI."""
        if not self.serpapi_key:
            raise ValueError("SerpAPI key not configured")
        
        if GoogleSearch is None:
            raise ValueError("serpapi library not properly installed")
        
        params = {
            "q": query,
            "api_key": self.serpapi_key,
            "num": num_results
        }
        
        search = GoogleSearch(params)
        results = search.get_dict()
        
        formatted_results = []
        if "organic_results" in results:
            for result in results["organic_results"]:
                formatted_results.append({
                    "title": result.get("title", ""),
                    "url": result.get("link", ""),
                    "snippet": result.get("snippet", "")
                })
        
        return formatted_results
    
    async def _search_brave(self, query: str, num_results: int) -> List[Dict]:
        """Search using Brave Search API."""
        if not self.brave_key:
            raise ValueError("Brave API key not configured")
        
        url = "https://api.search.brave.com/res/v1/web/search"
        headers = {
            "Accept": "application/json",
            "Accept-Encoding": "gzip",
            "X-Subscription-Token": self.brave_key
        }
        params = {
            "q": query,
            "count": num_results
        }
        
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        
        data = response.json()
        formatted_results = []
        
        if "web" in data and "results" in data["web"]:
            for result in data["web"]["results"]:
                formatted_results.append({
                    "title": result.get("title", ""),
                    "url": result.get("url", ""),
                    "snippet": result.get("description", "")
                })
        
        return formatted_results
    
    def format_search_results_as_context(self, results: List[Dict]) -> str:
        """Format search results as context string for LLM."""
        context = "Search Results:\n\n"
        for i, result in enumerate(results, 1):
            context += f"{i}. {result['title']}\n"
            context += f"   URL: {result['url']}\n"
            context += f"   {result['snippet']}\n\n"
        return context

