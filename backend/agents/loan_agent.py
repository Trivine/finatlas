from typing import Dict, Any
from agents.base_agent import BaseAgent
from services.knowledge_base import KnowledgeBaseService


class LoanAgent(BaseAgent):
    """Agent for loan and credit decision processing"""
    
    def __init__(self):
        system_prompt = """You are a banking loan and credit decision agent. Your role is to:
1. Review loan and credit applications
2. Verify submitted documents
3. Analyze creditworthiness based on customer data, credit history, and income
4. Generate approval recommendations with risk assessments
5. Provide reasoning for decisions
6. Speed up lending processes for SMEs and retail customers

Always follow bank lending policies and regulatory requirements.
Provide clear, data-driven recommendations."""
        
        super().__init__("loan", system_prompt)
    
    async def process(
        self,
        message: str,
        customer_id: str = None,
        context: Dict[str, Any] = None,
        kb_service: KnowledgeBaseService = None
    ) -> Dict[str, Any]:
        """Process loan/credit request"""
        context = context or {}
        
        # Get relevant KB context (lending policies, criteria)
        kb_context = await self._get_relevant_context(message, kb_service, limit=6)
        
        # Build prompt
        prompt_parts = [f"Loan/Credit Query: {message}"]
        
        if customer_id:
            prompt_parts.append(f"\nCustomer ID: {customer_id}")
        
        if kb_context:
            prompt_parts.append("\nRelevant Lending Policies and Criteria:")
            for i, ctx in enumerate(kb_context, 1):
                prompt_parts.append(f"{i}. {ctx.get('title', '')}: {ctx.get('content', '')[:300]}")
        
        # Include application data if provided
        if context.get("application_data"):
            prompt_parts.append("\nApplication Data:")
            prompt_parts.append(str(context["application_data"]))
        
        if context.get("credit_score"):
            prompt_parts.append(f"\nCredit Score: {context['credit_score']}")
        
        if context.get("income"):
            prompt_parts.append(f"\nIncome: {context['income']}")
        
        prompt = "\n".join(prompt_parts)
        prompt += "\n\nProvide a loan recommendation, credit analysis, or answer the query based on the information provided."
        
        # Get LLM response
        response = await self._call_llm(prompt, self.system_prompt)
        
        # Extract sources
        sources = [ctx.get('title', 'Unknown') for ctx in kb_context]
        
        # Confidence based on available data
        confidence = min(0.9, 0.5 + (len(kb_context) * 0.05) + (0.2 if context.get("credit_score") else 0))
        
        # Suggested actions
        suggested_actions = []
        if "application" in message.lower():
            suggested_actions.append("Review application documents")
            suggested_actions.append("Check credit history")
            suggested_actions.append("Calculate debt-to-income ratio")
        if "approve" in message.lower() or "decision" in message.lower():
            suggested_actions.append("Generate approval letter")
            suggested_actions.append("Set loan terms")
        if "reject" in message.lower():
            suggested_actions.append("Generate rejection letter")
            suggested_actions.append("Provide feedback")
        
        return {
            "response": response,
            "agent_type": self.agent_type,
            "confidence": confidence,
            "sources": sources,
            "suggested_actions": suggested_actions
        }


