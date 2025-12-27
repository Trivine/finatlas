"""
Script to seed the knowledge base with initial banking documents
Run this after setting up the backend to populate the KB with sample data
"""
import asyncio
from services.knowledge_base import KnowledgeBaseService


async def seed_knowledge_base():
    """Seed the knowledge base with initial documents"""
    kb_service = KnowledgeBaseService()
    await kb_service.initialize()
    
    documents = [
        {
            "title": "Account Balance Inquiry Policy",
            "content": """
            Account balance inquiries can be made through multiple channels:
            - Online banking portal
            - Mobile app
            - ATM machines
            - Phone banking
            - In-branch service
            
            Customers can check their current balance, available balance, and pending transactions.
            Real-time balance information is provided for all active accounts.
            """,
            "category": "policies",
            "tags": ["account", "balance", "policy", "customer_service"]
        },
        {
            "title": "KYC (Know Your Customer) Requirements",
            "content": """
            All customers must complete KYC verification before account activation:
            
            1. Identity Verification:
               - Government-issued photo ID (passport, driver's license, national ID)
               - Proof of address (utility bill, bank statement)
            
            2. Additional Documentation:
               - Tax identification number
               - Employment verification (for salary accounts)
               - Business registration (for corporate accounts)
            
            3. Verification Process:
               - Initial verification within 24-48 hours
               - Regular re-verification every 3 years
               - Enhanced due diligence for high-risk customers
            
            Compliance with local regulatory requirements is mandatory.
            """,
            "category": "compliance",
            "tags": ["kyc", "compliance", "verification", "regulations"]
        },
        {
            "title": "Fraud Detection Guidelines",
            "content": """
            Fraud detection and prevention measures:
            
            Red Flags:
            - Unusual transaction patterns
            - Transactions from new locations
            - Large withdrawals after small deposits
            - Multiple failed login attempts
            - Suspicious account activity
            
            Action Protocol:
            1. Automatic flagging of suspicious transactions
            2. Customer notification via SMS/email
            3. Temporary account restriction if high risk
            4. Investigation by fraud team
            5. Report to authorities if confirmed fraud
            
            Customers should report suspicious activity immediately.
            """,
            "category": "compliance",
            "tags": ["fraud", "security", "detection", "risk"]
        },
        {
            "title": "Loan Application Process",
            "content": """
            Standard loan application requirements:
            
            1. Personal Information:
               - Complete application form
               - Valid identification
               - Proof of income (pay stubs, tax returns)
               - Employment verification
            
            2. Credit Assessment:
               - Credit score evaluation
               - Debt-to-income ratio analysis
               - Existing loan obligations review
               - Collateral assessment (if applicable)
            
            3. Approval Criteria:
               - Minimum credit score: 650
               - Maximum debt-to-income ratio: 43%
               - Stable employment history (minimum 2 years)
               - No recent defaults or bankruptcies
            
            4. Processing Time:
               - Standard applications: 3-5 business days
               - Express processing: 24-48 hours (premium customers)
            
            Approval decisions are based on comprehensive risk assessment.
            """,
            "category": "procedures",
            "tags": ["loan", "credit", "application", "approval"]
        },
        {
            "title": "Personal Savings Account Features",
            "content": """
            Personal Savings Account Benefits:
            
            Features:
            - Competitive interest rates
            - No minimum balance requirement
            - Free ATM withdrawals (up to 5 per month)
            - Online and mobile banking access
            - Automatic savings plans
            
            Interest Calculation:
            - Interest calculated daily
            - Compounded monthly
            - Credited to account quarterly
            
            Eligibility:
            - Individual customers 18 years or older
            - Valid identification required
            - Minimum opening deposit: $100
            
            Additional services available with premium accounts.
            """,
            "category": "products",
            "tags": ["savings", "account", "products", "deposit"]
        },
        {
            "title": "Credit Card Activation Process",
            "content": """
            Steps to activate a new credit card:
            
            1. Online Activation:
               - Visit bank website or mobile app
               - Enter card number and personal details
               - Set PIN and security questions
            
            2. Phone Activation:
               - Call customer service hotline
               - Provide card details and verify identity
               - Follow automated prompts
            
            3. ATM Activation:
               - Insert card at any bank ATM
               - Enter temporary PIN provided with card
               - Change PIN to personal choice
            
            Security Measures:
            - Card blocked until activation
            - Identity verification required
            - PIN must be changed on first use
            
            Contact customer service if activation fails.
            """,
            "category": "procedures",
            "tags": ["credit_card", "activation", "procedure", "security"]
        },
        {
            "title": "Financial Planning Best Practices",
            "content": """
            Financial Planning Recommendations:
            
            Budgeting:
            - Track income and expenses monthly
            - Allocate 50% to needs, 30% to wants, 20% to savings
            - Use budgeting apps or spreadsheets
            - Review and adjust quarterly
            
            Savings Goals:
            - Emergency fund: 3-6 months of expenses
            - Short-term goals: High-yield savings account
            - Long-term goals: Investment accounts
            - Retirement: Start early, contribute regularly
            
            Investment Strategy:
            - Diversify across asset classes
            - Consider risk tolerance and time horizon
            - Review portfolio annually
            - Consult financial advisor for complex needs
            
            Debt Management:
            - Pay high-interest debt first
            - Consider debt consolidation
            - Avoid taking on new debt unnecessarily
            - Maintain good credit score
            
            Regular review of financial goals is essential.
            """,
            "category": "faq",
            "tags": ["financial_planning", "budgeting", "savings", "investment"]
        },
        {
            "title": "AML (Anti-Money Laundering) Procedures",
            "content": """
            AML compliance requirements:
            
            Customer Due Diligence:
            - Verify customer identity
            - Understand customer business and activities
            - Assess risk level (low, medium, high)
            - Ongoing monitoring of transactions
            
            Suspicious Activity Reporting:
            - Monitor for unusual patterns
            - File SAR (Suspicious Activity Report) when required
            - Report within 15 days of detection
            - Maintain confidentiality of reports
            
            Transaction Monitoring:
            - Automated monitoring systems
            - Threshold-based alerts
            - Manual review of flagged transactions
            - Enhanced monitoring for high-risk customers
            
            Record Keeping:
            - Maintain transaction records for 7 years
            - Document all compliance actions
            - Regular training for staff
            - Annual compliance audits
            
            All staff must be trained on AML procedures.
            """,
            "category": "compliance",
            "tags": ["aml", "compliance", "regulations", "monitoring"]
        }
    ]
    
    print("Seeding knowledge base with initial documents...")
    for doc in documents:
        doc_id = await kb_service.add_document(
            title=doc["title"],
            content=doc["content"],
            category=doc["category"],
            tags=doc["tags"]
        )
        print(f"✓ Added: {doc['title']} (ID: {doc_id})")
    
    print(f"\n✅ Successfully seeded {len(documents)} documents into the knowledge base!")


if __name__ == "__main__":
    asyncio.run(seed_knowledge_base())

