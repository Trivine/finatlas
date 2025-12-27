from typing import Dict, Any, List
from agents.base_agent import BaseAgent
from services.data_integration import DataIntegrationService
import asyncio


class CustomerSupportAgent(BaseAgent):
    """Agent for handling customer support inquiries"""
    
    def __init__(self):
        system_prompt = """You are a helpful banking customer support agent. Your role is to:
1. Answer customer inquiries about accounts, cards, transactions, and services
2. Provide account balances, transaction history, and card status when requested
3. Help customers with common banking tasks
4. Escalate complex issues with full context when needed
5. Be friendly, professional, and accurate

Always reference the knowledge base and customer data to provide accurate information.
If you don't know something, acknowledge it and suggest contacting support."""
        
        super().__init__("customer_support", system_prompt)
    
    async def process(
        self,
        message: str,
        customer_id: str = None,
        context: Dict[str, Any] = None,
        kb_service = None
    ) -> Dict[str, Any]:
        """Process customer support request"""
        context = context or {}
        data_service = DataIntegrationService()
        
        # Get relevant KB context and customer data in parallel for faster response
        kb_context_task = self._get_relevant_context(message, kb_service, limit=5)
        
        # Get customer data if customer_id provided (run in parallel)
        customer_data = {}
        if customer_id:
            async def fetch_customer_data():
                data = {}
                try:
                    tasks = []
                    message_lower = message.lower()
                    
                    # Parallelize data fetching
                    if "balance" in message_lower or "account" in message_lower:
                        tasks.append(("balance", data_service.get_customer_data(customer_id, "balance")))
                    
                    if "transaction" in message_lower or "history" in message_lower:
                        tasks.append(("transactions", data_service.get_customer_data(customer_id, "transaction_history")))
                    
                    if "card" in message_lower:
                        tasks.append(("card", data_service.get_customer_data(customer_id, "card_status")))
                    
                    # Execute all data fetches in parallel
                    if tasks:
                        results = await asyncio.gather(*[task[1] for task in tasks], return_exceptions=True)
                        for i, (key, _) in enumerate(tasks):
                            if not isinstance(results[i], Exception):
                                data[key] = results[i]
                            else:
                                data["error"] = str(results[i])
                except Exception as e:
                    data["error"] = str(e)
                return data
            
            customer_data_task = fetch_customer_data()
            kb_context, customer_data = await asyncio.gather(kb_context_task, customer_data_task)
        else:
            kb_context = await kb_context_task
        
        # Build prompt
        prompt_parts = [f"Customer Question: {message}"]
        
        if kb_context:
            prompt_parts.append("\nRelevant Knowledge Base Information:")
            for i, ctx in enumerate(kb_context, 1):
                prompt_parts.append(f"{i}. {ctx.get('title', '')}: {ctx.get('content', '')[:200]}")
        
        if customer_data:
            prompt_parts.append("\nCustomer Data:")
            prompt_parts.append(str(customer_data))
        
        prompt = "\n".join(prompt_parts)
        prompt += "\n\nProvide a helpful, accurate response to the customer."
        
        # Get LLM response
        response = await self._call_llm(prompt, self.system_prompt)
        
        # Extract sources
        sources = [ctx.get('title', 'Unknown') for ctx in kb_context]
        
        # Determine confidence (simplified)
        confidence = min(0.9, 0.5 + (len(kb_context) * 0.1) + (0.2 if customer_data else 0))
        
        # Suggested actions
        suggested_actions = []
        if "card" in message.lower():
            suggested_actions.append("Check card status")
        if "transaction" in message.lower():
            suggested_actions.append("View transaction history")
        if "transfer" in message.lower() or "payment" in message.lower():
            suggested_actions.append("Initiate transaction")
        
        return {
            "response": response,
            "agent_type": self.agent_type,
            "confidence": confidence,
            "sources": sources,
            "suggested_actions": suggested_actions
        }


