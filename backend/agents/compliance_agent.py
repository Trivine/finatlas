from typing import Dict, Any
from agents.base_agent import BaseAgent
from services.knowledge_base import KnowledgeBaseService


class ComplianceAgent(BaseAgent):
    """Agent for compliance, risk management, KYC, fraud detection, and AML"""
    
    def __init__(self):
        system_prompt = """You are a banking compliance and risk management agent. Your role is to:
1. Perform KYC (Know Your Customer) checks and validations
2. Detect potential fraud by analyzing transaction patterns
3. Conduct AML (Anti-Money Laundering) investigations
4. Ensure compliance with banking regulations
5. Cross-reference customer profiles, transactions, and regulatory rules
6. Flag suspicious activities and provide risk assessments

Always prioritize security, compliance, and regulatory requirements.
Be thorough and accurate in your analysis."""
        
        super().__init__("compliance", system_prompt)
    
    async def process(
        self,
        message: str,
        customer_id: str = None,
        context: Dict[str, Any] = None,
        kb_service: KnowledgeBaseService = None
    ) -> Dict[str, Any]:
        """Process compliance/risk request"""
        context = context or {}
        
        # Get relevant KB context (regulatory rules, policies)
        kb_context = await self._get_relevant_context(message, kb_service, limit=7)
        
        # Build prompt with compliance focus
        prompt_parts = [f"Compliance/Risk Query: {message}"]
        
        if customer_id:
            prompt_parts.append(f"\nCustomer ID: {customer_id}")
            prompt_parts.append("Note: Customer transaction data should be analyzed for patterns, anomalies, and compliance issues.")
        
        if kb_context:
            prompt_parts.append("\nRelevant Regulatory and Policy Information:")
            for i, ctx in enumerate(kb_context, 1):
                prompt_parts.append(f"{i}. {ctx.get('title', '')}: {ctx.get('content', '')[:300]}")
        
        if context.get("transaction_data"):
            prompt_parts.append("\nTransaction Data:")
            prompt_parts.append(str(context["transaction_data"]))
        
        prompt = "\n".join(prompt_parts)
        prompt += "\n\nProvide a compliance analysis, risk assessment, or recommendation based on the query."
        
        # Get LLM response
        response = await self._call_llm(prompt, self.system_prompt)
        
        # Extract sources
        sources = [ctx.get('title', 'Unknown') for ctx in kb_context]
        
        # Higher confidence if we have regulatory context
        confidence = min(0.95, 0.6 + (len(kb_context) * 0.05))
        
        # Suggested actions for compliance
        suggested_actions = []
        if "kyc" in message.lower():
            suggested_actions.append("Run KYC verification")
            suggested_actions.append("Check customer documents")
        if "fraud" in message.lower() or "suspicious" in message.lower():
            suggested_actions.append("Flag for review")
            suggested_actions.append("Freeze account if needed")
        if "aml" in message.lower():
            suggested_actions.append("Generate AML report")
            suggested_actions.append("File suspicious activity report")
        
        return {
            "response": response,
            "agent_type": self.agent_type,
            "confidence": confidence,
            "sources": sources,
            "suggested_actions": suggested_actions
        }


