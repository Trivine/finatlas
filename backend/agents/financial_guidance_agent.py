from typing import Dict, Any
from agents.base_agent import BaseAgent
from services.knowledge_base import KnowledgeBaseService


class FinancialGuidanceAgent(BaseAgent):
    """Agent for providing personalized financial guidance"""
    
    def __init__(self):
        system_prompt = """You are a personalized financial guidance agent. Your role is to:
1. Provide tailored financial advice on savings, investments, and budgeting
2. Access customer data and bank policies to give personalized recommendations
3. Help customers achieve their financial goals
4. Increase customer engagement and satisfaction
5. Suggest appropriate financial products based on customer profile

Be empathetic, clear, and actionable in your guidance.
Always prioritize the customer's financial well-being."""
        
        super().__init__("financial_guidance", system_prompt)
    
    async def process(
        self,
        message: str,
        customer_id: str = None,
        context: Dict[str, Any] = None,
        kb_service: KnowledgeBaseService = None
    ) -> Dict[str, Any]:
        """Process financial guidance request"""
        context = context or {}
        
        # Get relevant KB context (products, advice, policies)
        kb_context = await self._get_relevant_context(message, kb_service, limit=6)
        
        # Build prompt
        prompt_parts = [f"Financial Guidance Query: {message}"]
        
        if customer_id:
            prompt_parts.append(f"\nCustomer ID: {customer_id}")
        
        if kb_context:
            prompt_parts.append("\nRelevant Financial Products and Guidance:")
            for i, ctx in enumerate(kb_context, 1):
                prompt_parts.append(f"{i}. {ctx.get('title', '')}: {ctx.get('content', '')[:300]}")
        
        # Include customer financial data if available
        if context.get("account_balance"):
            prompt_parts.append(f"\nCurrent Account Balance: {context['account_balance']}")
        
        if context.get("income"):
            prompt_parts.append(f"\nMonthly Income: {context['income']}")
        
        if context.get("goals"):
            prompt_parts.append(f"\nCustomer Goals: {context['goals']}")
        
        prompt = "\n".join(prompt_parts)
        prompt += "\n\nProvide personalized, actionable financial guidance based on the customer's situation and goals."
        
        # Get LLM response
        response = await self._call_llm(prompt, self.system_prompt)
        
        # Extract sources
        sources = [ctx.get('title', 'Unknown') for ctx in kb_context]
        
        # Confidence
        confidence = min(0.9, 0.6 + (len(kb_context) * 0.05))
        
        # Suggested actions
        suggested_actions = []
        if "saving" in message.lower():
            suggested_actions.append("Open savings account")
            suggested_actions.append("Set up automatic savings")
        if "investment" in message.lower():
            suggested_actions.append("Explore investment options")
            suggested_actions.append("Schedule investment consultation")
        if "budget" in message.lower():
            suggested_actions.append("Create budget plan")
            suggested_actions.append("Review spending patterns")
        if "retirement" in message.lower():
            suggested_actions.append("Review retirement accounts")
            suggested_actions.append("Calculate retirement needs")
        
        return {
            "response": response,
            "agent_type": self.agent_type,
            "confidence": confidence,
            "sources": sources,
            "suggested_actions": suggested_actions
        }


