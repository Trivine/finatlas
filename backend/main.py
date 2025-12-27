from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import uvicorn
from contextlib import asynccontextmanager
from fastapi import UploadFile as UploadFileType
import aiofiles
import asyncio

from agents.agent_manager import AgentManager
from services.knowledge_base_optimized import CachedKnowledgeBaseService
from services.data_integration import DataIntegrationService
from config.settings import settings

# Use optimized knowledge base service
KnowledgeBaseService = CachedKnowledgeBaseService


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    app.state.agent_manager = AgentManager()
    app.state.kb_service = CachedKnowledgeBaseService(cache_ttl=300)  # 5 minute cache
    app.state.data_integration = DataIntegrationService()
    await app.state.kb_service.initialize()
    yield
    # Shutdown
    await app.state.kb_service.cleanup()


app = FastAPI(
    title="FinAtlas Banking AI Support",
    description="AI-powered banking support system with multi-agent architecture",
    version="1.0.0",
    lifespan=lifespan,
    max_request_size=10 * 1024 * 1024  # 10MB max request size
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "http://localhost:3002",
        "http://localhost:5173",
        "https://dec035vlepk5b.cloudfront.net",  # CloudFront frontend
    ],
    allow_origin_regex=r"https://.*\.cloudfront\.net",  # Allow any CloudFront distribution
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    max_age=3600,
)


# Request/Response Models
class ChatRequest(BaseModel):
    message: str
    agent_type: str  # customer_support, compliance, loan, financial_guidance
    customer_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None


class ChatResponse(BaseModel):
    response: str
    agent_type: str
    confidence: float
    sources: List[str]
    suggested_actions: Optional[List[str]] = None
    processing_time: Optional[float] = None


class KBUploadRequest(BaseModel):
    title: str
    content: str
    category: str
    tags: List[str]
    metadata: Optional[Dict[str, Any]] = None


class CustomerQuery(BaseModel):
    customer_id: str
    query_type: str  # balance, transaction_history, card_status, etc.


@app.get("/")
async def root():
    return {"message": "FinAtlas Banking AI Support API", "version": "1.0.0"}


@app.get("/health")
async def health_check():
    return {"status": "healthy", "agents": ["customer_support", "compliance", "loan", "financial_guidance"]}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Main chat endpoint for interacting with AI agents (optimized)"""
    import time
    start_time = time.time()
    
    try:
        agent_manager: AgentManager = app.state.agent_manager
        kb_service: KnowledgeBaseService = app.state.kb_service
        
        response = await agent_manager.process_request(
            message=request.message,
            agent_type=request.agent_type,
            customer_id=request.customer_id,
            context=request.context or {},
            kb_service=kb_service
        )
        
        elapsed = time.time() - start_time
        response["processing_time"] = round(elapsed, 3)  # Add processing time to response
        
        return ChatResponse(**response)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/knowledge-base/upload")
async def upload_knowledge(request: KBUploadRequest):
    """Upload content to knowledge base (with automatic chunking for large documents)"""
    try:
        kb_service: KnowledgeBaseService = app.state.kb_service
        result = await kb_service.add_document(
            title=request.title,
            content=request.content,
            category=request.category,
            tags=request.tags,
            metadata=request.metadata or {},
            chunk_document=True  # Enable chunking for better search
        )
        return {
            "status": "success",
            "document_id": result["document_id"],
            "chunks_created": result["chunks_created"],
            "message": f"Document uploaded and split into {result['chunks_created']} chunks"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/knowledge-base/upload-file")
async def upload_file(file: UploadFile = File(...), category: str = "general", tags: str = ""):
    """Upload file to knowledge base with chunking (supports up to 10MB)"""
    try:
        # Check file size (10MB limit)
        MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
        
        # Read file content
        content = await file.read()
        
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"File size ({len(content)} bytes) exceeds maximum allowed size (10MB)"
            )
        
        # Decode content (handle different encodings)
        try:
            content_str = content.decode('utf-8')
        except UnicodeDecodeError:
            try:
                content_str = content.decode('latin-1')
            except UnicodeDecodeError:
                raise HTTPException(
                    status_code=400,
                    detail="File encoding not supported. Please use UTF-8 or Latin-1 encoded text files."
                )
        
        kb_service: KnowledgeBaseService = app.state.kb_service
        tag_list = [tag.strip() for tag in tags.split(",") if tag.strip()]
        
        # Add document with chunking enabled
        result = await kb_service.add_document(
            title=file.filename or "Uploaded File",
            content=content_str,
            category=category,
            tags=tag_list,
            metadata={
                "filename": file.filename,
                "file_type": file.content_type,
                "file_size": len(content)
            },
            chunk_document=True  # Enable chunking for large files
        )
        
        return {
            "status": "success",
            "document_id": result["document_id"],
            "chunks_created": result["chunks_created"],
            "filename": file.filename,
            "file_size": len(content),
            "message": f"File uploaded and split into {result['chunks_created']} chunks for better search"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error uploading file: {str(e)}")


@app.get("/api/knowledge-base/search")
async def search_knowledge_base(query: str, limit: int = 5, category: Optional[str] = None, use_cache: bool = True):
    """Search knowledge base (optimized with caching)"""
    try:
        kb_service: KnowledgeBaseService = app.state.kb_service
        results = await kb_service.search(query, limit=limit, category=category, use_cache=use_cache)
        return {"results": results, "count": len(results)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/knowledge-base/documents")
async def list_documents(category: Optional[str] = None, limit: int = 50):
    """List all documents in knowledge base"""
    try:
        kb_service: KnowledgeBaseService = app.state.kb_service
        documents = await kb_service.list_documents(category=category, limit=limit)
        return {"documents": documents}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/knowledge-base/{document_id}")
async def delete_document(document_id: str):
    """Delete a document from knowledge base"""
    try:
        kb_service: KnowledgeBaseService = app.state.kb_service
        await kb_service.delete_document(document_id)
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/customer/query")
async def customer_query(request: CustomerQuery):
    """Query customer data (balance, transactions, etc.)"""
    try:
        data_integration: DataIntegrationService = app.state.data_integration
        result = await data_integration.get_customer_data(
            customer_id=request.customer_id,
            query_type=request.query_type
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/analytics/usage")
async def get_usage_analytics():
    """Get usage analytics with performance metrics"""
    try:
        agent_manager: AgentManager = app.state.agent_manager
        kb_service: KnowledgeBaseService = app.state.kb_service
        
        agent_analytics = await agent_manager.get_analytics()
        kb_performance = kb_service.get_performance_stats()
        
        return {
            **agent_analytics,
            "knowledge_base_performance": kb_performance
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/performance/stats")
async def get_performance_stats():
    """Get detailed performance statistics"""
    try:
        kb_service: KnowledgeBaseService = app.state.kb_service
        stats = kb_service.get_performance_stats()
        return {
            "knowledge_base": stats,
            "recommendations": _generate_performance_recommendations(stats)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def _generate_performance_recommendations(stats: Dict[str, Any]) -> List[str]:
    """Generate performance improvement recommendations"""
    recommendations = []
    
    avg_time = stats.get("average_search_time", 0)
    cache_hit_rate = stats.get("cache_hit_rate", 0)
    
    if avg_time > 1.0:
        recommendations.append(f"Average search time is {avg_time:.2f}s - consider optimizing queries or increasing cache TTL")
    
    if cache_hit_rate < 0.3:
        recommendations.append(f"Cache hit rate is {cache_hit_rate:.1%} - consider increasing cache TTL or optimizing cache keys")
    
    if avg_time > 0.5 and cache_hit_rate < 0.5:
        recommendations.append("Consider using batch search for multiple queries")
    
    if stats.get("cache_size", 0) > 500:
        recommendations.append("Cache size is large - consider reducing cache TTL or implementing cache eviction")
    
    return recommendations


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
