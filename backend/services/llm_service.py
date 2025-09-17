from openai import OpenAI
import google.generativeai as genai
import httpx
from typing import Optional, Dict, Any
import os
from dotenv import load_dotenv

load_dotenv()

class LLMService:
    def __init__(self):
        # Initialize OpenAI
        self.openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
        # Initialize Gemini
        genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
        
        # Initialize SerpAPI
        self.serpapi_key = os.getenv("SERPAPI_API_KEY")

    async def generate_response(
        self, 
        query: str, 
        context: Optional[str] = None,
        provider: str = "openai",
        model: str = "gpt-3.5-turbo",
        temperature: float = 0.7,
        max_tokens: int = 1000,
        custom_prompt: Optional[str] = None,
        use_web_search: bool = False
    ) -> Dict[str, Any]:
        """Generate response using specified LLM provider"""
        
        # Prepare the prompt
        prompt = self._prepare_prompt(query, context, custom_prompt)
        
        # Add web search if requested
        web_results = None
        if use_web_search:
            web_results = await self._search_web(query)
            if web_results:
                prompt += f"\n\nWeb search results:\n{web_results}"
        
        try:
            if provider.lower() == "openai":
                response = await self._call_openai(prompt, model, temperature, max_tokens)
            elif provider.lower() == "gemini":
                response = await self._call_gemini(prompt, model, temperature, max_tokens)
            else:
                raise ValueError(f"Unsupported provider: {provider}")
            
            return {
                "response": response,
                "provider": provider,
                "model": model,
                "web_results": web_results,
                "success": True
            }
            
        except Exception as e:
            return {
                "response": f"Error generating response: {str(e)}",
                "provider": provider,
                "model": model,
                "web_results": web_results,
                "success": False,
                "error": str(e)
            }

    def _prepare_prompt(self, query: str, context: Optional[str] = None, custom_prompt: Optional[str] = None) -> str:
        """Prepare the prompt for the LLM"""
        if custom_prompt:
            base_prompt = custom_prompt
        else:
            base_prompt = "You are a helpful AI assistant. Please answer the following question based on the provided context."
        
        if context:
            base_prompt += f"\n\nContext:\n{context}"
        
        base_prompt += f"\n\nQuestion: {query}"
        
        return base_prompt

    async def _call_openai(self, prompt: str, model: str, temperature: float, max_tokens: int) -> str:
        """Call OpenAI API"""
        try:
            response = self.openai_client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")

    async def _call_gemini(self, prompt: str, model: str, temperature: float, max_tokens: int) -> str:
        """Call Google Gemini API"""
        try:
            model_instance = genai.GenerativeModel(model)
            response = await model_instance.generate_content_async(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=temperature,
                    max_output_tokens=max_tokens
                )
            )
            return response.text
        except Exception as e:
            raise Exception(f"Gemini API error: {str(e)}")

    async def _search_web(self, query: str) -> Optional[str]:
        """Search the web using SerpAPI"""
        if not self.serpapi_key:
            return None
        
        try:
            async with httpx.AsyncClient() as client:
                params = {
                    "q": query,
                    "api_key": self.serpapi_key,
                    "engine": "google",
                    "num": 5
                }
                
                response = await client.get("https://serpapi.com/search", params=params)
                data = response.json()
                
                if "organic_results" in data:
                    results = []
                    for result in data["organic_results"][:3]:  # Top 3 results
                        title = result.get("title", "")
                        snippet = result.get("snippet", "")
                        link = result.get("link", "")
                        results.append(f"Title: {title}\nSnippet: {snippet}\nLink: {link}")
                    
                    return "\n\n".join(results)
                
                return None
                
        except Exception as e:
            print(f"Web search error: {e}")
            return None

    def get_available_models(self) -> Dict[str, list]:
        """Get available models for each provider"""
        return {
            "openai": [
                "gpt-3.5-turbo",
                "gpt-3.5-turbo-16k",
                "gpt-4",
                "gpt-4-turbo-preview"
            ],
            "gemini": [
                "gemini-pro",
                "gemini-pro-vision"
            ]
        }

    def validate_provider_config(self, provider: str, model: str) -> bool:
        """Validate if the provider and model combination is valid"""
        available_models = self.get_available_models()
        return provider.lower() in available_models and model in available_models[provider.lower()]
