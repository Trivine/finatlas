# FinAtlas - Banking AI Support System

A comprehensive AI-powered banking support system built with FastAPI, React, ChromaDB, and Ollama. This system provides intelligent assistance for customer support, compliance, loan processing, and financial guidance.

## Features

### 🤖 Multi-Agent Architecture
- **Customer Support Agent**: Handles account inquiries, transaction history, card status
- **Compliance Agent**: KYC checks, fraud detection, AML investigations
- **Loan Agent**: Credit analysis, loan recommendations, document verification
- **Financial Guidance Agent**: Personalized financial advice and product recommendations

### 📚 Knowledge Base Management
- Centralized document repository using ChromaDB
- Vector search for intelligent document retrieval
- Support for multiple document categories (policies, procedures, regulations, etc.)
- File upload and content management

### 🔗 Data Integration
- Mock core banking system integration
- Customer data retrieval (balances, transactions, card status)
- Extensible architecture for real banking system connections

### 📊 Analytics Dashboard
- Real-time usage statistics
- Agent performance metrics
- Request tracking and analytics

## Tech Stack

### Backend
- **FastAPI**: Modern Python web framework
- **ChromaDB**: Vector database for knowledge base
- **Ollama**: Local LLM integration
- **Python 3.9+**

### Frontend
- **React 18**: Modern UI framework
- **Vite**: Fast build tool
- **Tailwind CSS**: Utility-first CSS framework
- **Axios**: HTTP client
- **React Router**: Client-side routing

## Installation

### Prerequisites
- Python 3.9 or higher
- Node.js 18 or higher
- Ollama installed and running (see [Ollama Installation](https://ollama.ai))

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file (copy from `.env.example`):
```bash
cp .env.example .env
```

5. Start Ollama and pull the model:
```bash
# Make sure Ollama is running
ollama pull llama2  # or your preferred model
```

6. Run the backend server:
```bash
python main.py
```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## Usage

### Starting the Application

1. **Start Ollama** (if not already running):
```bash
ollama serve
```

2. **Start the Backend** (in one terminal):
```bash
cd backend
source venv/bin/activate
python main.py
```

3. **Start the Frontend** (in another terminal):
```bash
cd frontend
npm run dev
```

4. Open your browser and navigate to `http://localhost:3000`

### Using the AI Agents

1. **Select an Agent Type**: Choose from Customer Support, Compliance, Loan, or Financial Guidance
2. **Enter Customer ID**: Use `CUST001` or `CUST002` for demo (or add your own)
3. **Send Messages**: Type your questions and get AI-powered responses

### Managing Knowledge Base

1. Navigate to the **Knowledge Base** section
2. **Search** for existing documents
3. **Add Documents** manually or upload files
4. Documents are automatically indexed and searchable by AI agents

### Viewing Analytics

1. Navigate to the **Analytics** section
2. View usage statistics and agent performance
3. Monitor system health and request patterns

## API Endpoints

### Chat
- `POST /api/chat` - Send a message to an AI agent

### Knowledge Base
- `GET /api/knowledge-base/documents` - List all documents
- `POST /api/knowledge-base/upload` - Upload a document
- `POST /api/knowledge-base/upload-file` - Upload a file
- `GET /api/knowledge-base/search` - Search documents
- `DELETE /api/knowledge-base/{document_id}` - Delete a document

### Customer Data
- `POST /api/customer/query` - Query customer data

### Analytics
- `GET /api/analytics/usage` - Get usage analytics

## Project Structure

```
FinAtlas/
├── backend/
│   ├── agents/
│   │   ├── base_agent.py
│   │   ├── customer_support_agent.py
│   │   ├── compliance_agent.py
│   │   ├── loan_agent.py
│   │   ├── financial_guidance_agent.py
│   │   └── agent_manager.py
│   ├── services/
│   │   ├── knowledge_base.py
│   │   └── data_integration.py
│   ├── config/
│   │   └── settings.py
│   ├── main.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatInterface.jsx
│   │   │   ├── KnowledgeBase.jsx
│   │   │   └── Analytics.jsx
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## Configuration

### Environment Variables

Backend `.env` file:
```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2
CHROMA_DB_PATH=./chroma_db
SECRET_KEY=your-secret-key-here
LOG_LEVEL=INFO
```

## Development

### Adding New Agents

1. Create a new agent class in `backend/agents/` inheriting from `BaseAgent`
2. Implement the `process` method
3. Register the agent in `AgentManager`

### Extending Data Integration

1. Modify `DataIntegrationService` to connect to real banking systems
2. Update API endpoints as needed
3. Ensure secure authentication and data handling

### Customizing UI

1. Modify components in `frontend/src/components/`
2. Update Tailwind configuration for custom styling
3. Add new routes in `App.jsx`

## Security Considerations

⚠️ **Important**: This is a development/demo system. For production use:

1. Implement proper authentication and authorization
2. Use secure API keys and secrets management
3. Encrypt sensitive data
4. Add rate limiting and input validation
5. Implement audit logging
6. Ensure compliance with banking regulations (PCI DSS, GDPR, etc.)
7. Use HTTPS/TLS for all communications
8. Implement proper error handling to avoid information leakage

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is provided as-is for educational and development purposes.

## Support

For issues and questions, please open an issue in the repository.

