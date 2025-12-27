import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Dict, Any, Optional
from config.settings import settings
from services.document_chunker import DocumentChunker
import uuid
import os
import asyncio


class KnowledgeBaseService:
    """Service for managing the knowledge base using ChromaDB"""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.db_path = settings.chroma_db_path
        os.makedirs(self.db_path, exist_ok=True)
        self.client = None
        self.collection = None
        self.chunker = DocumentChunker(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    
    async def initialize(self):
        """Initialize ChromaDB client and collection"""
        try:
            self.client = chromadb.PersistentClient(
                path=self.db_path,
                settings=ChromaSettings(anonymized_telemetry=False)
            )
            
            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name="banking_knowledge_base",
                metadata={"description": "Banking knowledge base with policies, procedures, and documents"}
            )
        except Exception as e:
            print(f"Error initializing ChromaDB: {e}")
            raise
    
    async def add_document(
        self,
        title: str,
        content: str,
        category: str,
        tags: List[str],
        metadata: Dict[str, Any] = None,
        chunk_document: bool = True
    ) -> Dict[str, Any]:
        """Add a document to the knowledge base (with optional chunking)"""
        if not self.collection:
            await self.initialize()
        
        doc_id = str(uuid.uuid4())
        base_metadata = {
            "title": title,
            "category": category,
            "tags": ",".join(tags),
            "document_id": doc_id,
            **(metadata or {})
        }
        
        if chunk_document and len(content) > 1000:  # Chunk if document is large
            # Chunk the document
            chunks = self.chunker.chunk_text(
                text=content,
                title=title,
                metadata=base_metadata
            )
            
            if not chunks:
                # Fallback if chunking produces no chunks
                chunks = [{
                    "content": content,
                    "metadata": base_metadata
                }]
            
            # Update total chunks count
            total_chunks = len(chunks)
            for chunk in chunks:
                chunk["metadata"]["total_chunks"] = total_chunks
            
            # Add all chunks to the collection asynchronously
            chunk_ids = [f"{doc_id}_chunk_{i}" for i in range(len(chunks))]
            chunk_contents = [chunk["content"] for chunk in chunks]
            chunk_metadatas = [chunk["metadata"] for chunk in chunks]
            
            # Use batch add for better performance
            self.collection.add(
                documents=chunk_contents,
                ids=chunk_ids,
                metadatas=chunk_metadatas
            )
            
            return {
                "document_id": doc_id,
                "chunks_created": total_chunks,
                "chunk_ids": chunk_ids
            }
        else:
            # Add as single document
            document_text = f"{title}\n\n{content}"
            
            self.collection.add(
                documents=[document_text],
                ids=[doc_id],
                metadatas=[base_metadata]
            )
            
            return {
                "document_id": doc_id,
                "chunks_created": 1,
                "chunk_ids": [doc_id]
            }
    
    async def search(
        self,
        query: str,
        limit: int = 5,
        category: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Search the knowledge base"""
        if not self.collection:
            await self.initialize()
        
        # Build where clause if category specified
        where = None
        if category:
            where = {"category": category}
        
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=limit,
                where=where
            )
            
            # Format results
            formatted_results = []
            if results['ids'] and len(results['ids'][0]) > 0:
                for i in range(len(results['ids'][0])):
                    formatted_results.append({
                        "id": results['ids'][0][i],
                        "title": results['metadatas'][0][i].get("title", "Unknown"),
                        "content": results['documents'][0][i],
                        "category": results['metadatas'][0][i].get("category", "general"),
                        "tags": results['metadatas'][0][i].get("tags", "").split(","),
                        "distance": results['distances'][0][i] if 'distances' in results else None
                    })
            
            return formatted_results
        except Exception as e:
            print(f"Error searching knowledge base: {e}")
            return []
    
    async def list_documents(
        self,
        category: Optional[str] = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """List documents in the knowledge base"""
        if not self.collection:
            await self.initialize()
        
        try:
            where = {"category": category} if category else None
            results = self.collection.get(
                limit=limit,
                where=where
            )
            
            formatted_results = []
            if results['ids']:
                for i in range(len(results['ids'])):
                    formatted_results.append({
                        "id": results['ids'][i],
                        "title": results['metadatas'][i].get("title", "Unknown"),
                        "category": results['metadatas'][i].get("category", "general"),
                        "tags": results['metadatas'][i].get("tags", "").split(","),
                        "content_preview": results['documents'][i][:200] if results['documents'] else ""
                    })
            
            return formatted_results
        except Exception as e:
            print(f"Error listing documents: {e}")
            return []
    
    async def delete_document(self, document_id: str):
        """Delete a document and all its chunks from the knowledge base"""
        if not self.collection:
            await self.initialize()
        
        try:
            # Delete main document
            self.collection.delete(ids=[document_id])
            
            # Delete all chunks (they have IDs like {document_id}_chunk_0, etc.)
            # First, get all documents with this document_id in metadata
            try:
                results = self.collection.get(
                    where={"document_id": document_id}
                )
                if results and results.get('ids'):
                    self.collection.delete(ids=results['ids'])
            except Exception:
                # If query fails, try to delete chunks by pattern
                # This is a fallback approach
                pass
        except Exception as e:
            print(f"Error deleting document: {e}")
            raise
    
    async def cleanup(self):
        """Cleanup resources"""
        # ChromaDB handles cleanup automatically
        pass


