from typing import Dict, Any
from agents.customer_support_agent import CustomerSupportAgent
from agents.compliance_agent import ComplianceAgent
from agents.loan_agent import LoanAgent
from agents.financial_guidance_agent import FinancialGuidanceAgent
from services.knowledge_base import KnowledgeBaseService


class AgentManager:
    """Manages all banking AI agents"""
    
    def __init__(self):
        self.agents = {
            "customer_support": CustomerSupportAgent(),
            "compliance": ComplianceAgent(),
            "loan": LoanAgent(),
            "financial_guidance": FinancialGuidanceAgent()
        }
        self.request_count = {agent_type: 0 for agent_type in self.agents.keys()}
    
    async def process_request(
        self,
        message: str,
        agent_type: str,
        customer_id: str = None,
        context: Dict[str, Any] = None,
        kb_service: KnowledgeBaseService = None
    ) -> Dict[str, Any]:
        """Route request to appropriate agent"""
        if agent_type not in self.agents:
            raise ValueError(f"Unknown agent type: {agent_type}. Available: {list(self.agents.keys())}")
        
        agent = self.agents[agent_type]
        self.request_count[agent_type] = self.request_count.get(agent_type, 0) + 1
        
        response = await agent.process(
            message=message,
            customer_id=customer_id,
            context=context or {},
            kb_service=kb_service
        )
        
        return response
    
    async def get_analytics(self) -> Dict[str, Any]:
        """Get usage analytics"""
        return {
            "total_requests": sum(self.request_count.values()),
            "requests_by_agent": self.request_count,
            "available_agents": list(self.agents.keys())
        }


