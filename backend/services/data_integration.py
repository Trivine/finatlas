from typing import Dict, Any, Optional
import random
from datetime import datetime, timedelta


class DataIntegrationService:
    """Service for integrating with core banking systems, CRM, etc."""
    
    def __init__(self):
        # In a real implementation, this would connect to actual banking systems
        # For now, we'll use mock data
        self.mock_customers = {
            "CUST001": {
                "name": "John Doe",
                "balance": 12500.50,
                "account_type": "Checking",
                "card_status": "Active",
                "transactions": self._generate_mock_transactions(10)
            },
            "CUST002": {
                "name": "Jane Smith",
                "balance": 45320.75,
                "account_type": "Savings",
                "card_status": "Active",
                "transactions": self._generate_mock_transactions(15)
            }
        }
    
    def _generate_mock_transactions(self, count: int) -> list:
        """Generate mock transaction data"""
        transactions = []
        for i in range(count):
            transactions.append({
                "id": f"TXN{random.randint(10000, 99999)}",
                "date": (datetime.now() - timedelta(days=random.randint(0, 30))).isoformat(),
                "amount": round(random.uniform(-500, 2000), 2),
                "description": random.choice([
                    "Grocery Store Purchase",
                    "ATM Withdrawal",
                    "Online Payment",
                    "Salary Deposit",
                    "Utility Bill Payment",
                    "Restaurant Payment"
                ]),
                "type": "debit" if random.random() > 0.3 else "credit"
            })
        return sorted(transactions, key=lambda x: x["date"], reverse=True)
    
    async def get_customer_data(
        self,
        customer_id: str,
        query_type: str
    ) -> Dict[str, Any]:
        """Get customer data from core banking systems"""
        
        customer = self.mock_customers.get(customer_id)
        if not customer:
            return {
                "error": "Customer not found",
                "customer_id": customer_id
            }
        
        if query_type == "balance":
            return {
                "customer_id": customer_id,
                "customer_name": customer["name"],
                "account_balance": customer["balance"],
                "account_type": customer["account_type"],
                "currency": "USD"
            }
        
        elif query_type == "transaction_history":
            return {
                "customer_id": customer_id,
                "customer_name": customer["name"],
                "transactions": customer["transactions"],
                "count": len(customer["transactions"])
            }
        
        elif query_type == "card_status":
            return {
                "customer_id": customer_id,
                "customer_name": customer["name"],
                "card_status": customer["card_status"],
                "card_type": "Debit Card",
                "last_four": "1234"
            }
        
        elif query_type == "profile":
            return {
                "customer_id": customer_id,
                "name": customer["name"],
                "account_type": customer["account_type"],
                "balance": customer["balance"]
            }
        
        else:
            return {
                "error": f"Unknown query type: {query_type}",
                "available_types": ["balance", "transaction_history", "card_status", "profile"]
            }
    
    async def get_credit_score(self, customer_id: str) -> Dict[str, Any]:
        """Get credit score for a customer"""
        # Mock implementation
        return {
            "customer_id": customer_id,
            "credit_score": random.randint(650, 850),
            "last_updated": datetime.now().isoformat()
        }
    
    async def check_kyc_status(self, customer_id: str) -> Dict[str, Any]:
        """Check KYC verification status"""
        # Mock implementation
        return {
            "customer_id": customer_id,
            "kyc_status": random.choice(["verified", "pending", "expired"]),
            "verification_date": (datetime.now() - timedelta(days=random.randint(0, 365))).isoformat()
        }
    
    async def analyze_transactions_for_fraud(
        self,
        customer_id: str,
        transaction_ids: Optional[list] = None
    ) -> Dict[str, Any]:
        """Analyze transactions for potential fraud"""
        customer = self.mock_customers.get(customer_id)
        if not customer:
            return {"error": "Customer not found"}
        
        # Mock fraud analysis
        risk_score = random.uniform(0, 1)
        return {
            "customer_id": customer_id,
            "risk_score": round(risk_score, 3),
            "risk_level": "high" if risk_score > 0.7 else "medium" if risk_score > 0.4 else "low",
            "flagged_transactions": [] if risk_score < 0.6 else customer["transactions"][:2],
            "analysis_date": datetime.now().isoformat()
        }


