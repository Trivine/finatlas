# FinAtlas Setup Guide

## Quick Start

### 1. Prerequisites

Ensure you have the following installed:
- **Python 3.9+**: [Download Python](https://www.python.org/downloads/)
- **Node.js 18+**: [Download Node.js](https://nodejs.org/)
- **Ollama**: [Install Ollama](https://ollama.ai)

### 2. Install Ollama and Download Model

```bash
# Install Ollama (macOS/Linux)
curl https://ollama.ai/install.sh | sh

# Or download from https://ollama.ai for your OS

# Start Ollama service
ollama serve

# In a new terminal, pull the model
ollama pull llama2

# Or use a smaller/faster model:
# ollama pull mistral
# ollama pull codellama
```

### 3. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env if needed (defaults should work)

# (Optional) Seed knowledge base with sample data
python seed_knowledge_base.py

# Start the backend server
python main.py
```

The backend will be available at `http://localhost:8000`

### 4. Frontend Setup

Open a new terminal:

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will be available at `http://localhost:3000`

### 5. Verify Installation

1. Open browser to `http://localhost:3000`
2. You should see the FinAtlas dashboard
3. Try sending a message in the AI Chat interface
4. Check the Knowledge Base section for documents
5. View Analytics to see usage statistics

## Troubleshooting

### Ollama Connection Issues

If you get errors connecting to Ollama:

1. Ensure Ollama is running: `ollama serve`
2. Check if the model is downloaded: `ollama list`
3. Test the connection: `ollama run llama2 "Hello"`
4. Update `.env` with correct `OLLAMA_BASE_URL` if different

### ChromaDB Issues

If ChromaDB fails to initialize:

1. Ensure write permissions in the backend directory
2. Check `CHROMA_DB_PATH` in `.env`
3. Delete `chroma_db` folder and restart (will recreate)

### Port Conflicts

If ports 8000 or 3000 are in use:

1. **Backend**: Change port in `main.py`:
   ```python
   uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
   ```

2. **Frontend**: Update `vite.config.js`:
   ```js
   server: {
     port: 3001,
     // ...
   }
   ```

### Python Import Errors

If you get import errors:

1. Ensure virtual environment is activated
2. Reinstall dependencies: `pip install -r requirements.txt`
3. Check Python version: `python --version` (should be 3.9+)

### Frontend Build Errors

If frontend fails to start:

1. Delete `node_modules` and `package-lock.json`
2. Run `npm install` again
3. Check Node.js version: `node --version` (should be 18+)

## Development Tips

### Adding New Documents to Knowledge Base

1. Use the UI: Navigate to Knowledge Base → Add Document
2. Use the API: `POST /api/knowledge-base/upload`
3. Use the seeder script: Add to `seed_knowledge_base.py` and run

### Testing Different LLM Models

1. Download a model: `ollama pull <model_name>`
2. Update `.env`: `OLLAMA_MODEL=<model_name>`
3. Restart backend server

### Mock Customer Data

Default customer IDs available:
- `CUST001` - John Doe
- `CUST002` - Jane Smith

To add more customers, edit `backend/services/data_integration.py`

## Production Deployment

⚠️ **This is a development/demo system. For production:**

1. Use production-grade LLM (OpenAI, Anthropic, etc.)
2. Implement proper authentication (JWT, OAuth2)
3. Set up HTTPS/TLS
4. Use production database (PostgreSQL, MongoDB)
5. Implement rate limiting
6. Add comprehensive logging and monitoring
7. Set up CI/CD pipeline
8. Follow security best practices
9. Ensure regulatory compliance (PCI DSS, GDPR, etc.)
10. Use environment-specific configuration

## Support

For issues:
1. Check the troubleshooting section
2. Review error logs in console
3. Open an issue in the repository

