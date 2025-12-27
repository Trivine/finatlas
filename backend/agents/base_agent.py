from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, TYPE_CHECKING
if TYPE_CHECKING:
    from services.knowledge_base_optimized import OptimizedKnowledgeBaseService as KnowledgeBaseService
else:
    # Use string type hint for runtime to avoid circular imports
    KnowledgeBaseService = None
from services.llm_cache import LLMCache
import asyncio


class BaseAgent(ABC):
    """Base class for all banking AI agents"""
    
    # Shared LLM cache across all agents
    _llm_cache = LLMCache(ttl_seconds=3600, max_size=1000)
    
    def __init__(self, agent_type: str, system_prompt: str, enable_cache: bool = True):
        self.agent_type = agent_type
        self.system_prompt = system_prompt
        self.enable_cache = enable_cache
    
    @abstractmethod
    async def process(
        self,
        message: str,
        customer_id: str = None,
        context: Dict[str, Any] = None,
        kb_service = None  # KnowledgeBaseService
    ) -> Dict[str, Any]:
        """Process a message and return response"""
        pass
    
    async def _get_relevant_context(
        self,
        message: str,
        kb_service,  # KnowledgeBaseService
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """Get relevant context from knowledge base (optimized with caching)"""
        if kb_service:
            # Use optimized search with caching
            results = await kb_service.search(message, limit=limit, use_cache=True)
            return results
        return []
    
    async def _call_llm(
        self,
        prompt: str,
        system_prompt: str = None,
        model: str = "llama2",
        use_cache: bool = True
    ) -> str:
        """Call Ollama LLM with caching support"""
        import ollama
        from config.settings import settings
        
        # Check cache first
        if use_cache and self.enable_cache:
            cached_response = self._llm_cache.get(prompt, system_prompt, model)
            if cached_response:
                return cached_response
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        try:
            # Use the configured model or fallback to the parameter
            model_name = settings.ollama_model if hasattr(settings, 'ollama_model') else model
            
            # Run LLM call in executor to avoid blocking
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: ollama.chat(model=model_name, messages=messages)
            )
            
            result = response['message']['content']
            
            # Cache the response
            if use_cache and self.enable_cache:
                self._llm_cache.set(prompt, result, system_prompt, model_name)
            
            return result
        except Exception as e:
            return f"Error calling LLM: {str(e)}"


