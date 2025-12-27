"""
Optimized knowledge base service with caching and performance improvements
"""
import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Dict, Any, Optional
from config.settings import settings
from services.document_chunker import DocumentChunker
from services.s3_storage import S3ChromaDBStorage
import uuid
import os
import asyncio
import time
from functools import lru_cache
from collections import defaultdict
import hashlib
import json
import atexit


class CachedKnowledgeBaseService:
    """Optimized knowledge base service with caching and S3 storage support"""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200, cache_ttl: int = 300):
        """
        Initialize optimized knowledge base service
        
        Args:
            chunk_size: Maximum characters per chunk
            chunk_overlap: Number of characters to overlap between chunks
            cache_ttl: Cache TTL in seconds (default 5 minutes)
        """
        # Use /tmp/chroma_db for local storage (ephemeral in containers)
        # S3 will handle persistence
        self.db_path = settings.chroma_db_path
        os.makedirs(self.db_path, exist_ok=True)
        self.client = None
        self.collection = None
        self.chunker = DocumentChunker(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
        self.cache_ttl = cache_ttl
        
        # S3 storage (if configured)
        self.s3_storage = None
        if settings.chroma_s3_bucket:
            self.s3_storage = S3ChromaDBStorage(
                local_path=self.db_path,
                s3_bucket=settings.chroma_s3_bucket,
                s3_prefix=settings.chroma_s3_prefix,
                aws_region=settings.aws_region
            )
            # Ensure bucket exists
            try:
                self.s3_storage.ensure_s3_bucket_exists()
            except Exception as e:
                print(f"Warning: Could not ensure S3 bucket exists: {e}")
        
        # In-memory cache for search results
        self._search_cache = {}
        self._cache_timestamps = {}
        
        # Performance metrics
        self._search_times = []
        self._cache_hits = 0
        self._cache_misses = 0
        
        # Register cleanup function
        atexit.register(self._sync_to_s3_on_exit)
    
    def _sync_to_s3_on_exit(self):
        """Sync to S3 on application exit"""
        if self.s3_storage:
            try:
                self.s3_storage.sync_to_s3()
            except Exception as e:
                print(f"Error syncing to S3 on exit: {e}")
    
    async def initialize(self):
        """Initialize ChromaDB client and collection"""
        try:
            # Sync from S3 first if configured
            if self.s3_storage:
                print("Syncing ChromaDB data from S3...")
                self.s3_storage.sync_from_s3()
            
            self.client = chromadb.PersistentClient(
                path=self.db_path,
                settings=ChromaSettings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            
            # Get or create collection with optimized settings
            self.collection = self.client.get_or_create_collection(
                name="banking_knowledge_base",
                metadata={"description": "Banking knowledge base with policies, procedures, and documents"},
                embedding_function=None  # Use default embedding function
            )
        except Exception as e:
            print(f"Error initializing ChromaDB: {e}")
            raise
    
    def _get_cache_key(self, query: str, limit: int, category: Optional[str] = None) -> str:
        """Generate cache key for search query"""
        cache_data = {
            "query": query.lower().strip(),
            "limit": limit,
            "category": category
        }
        cache_str = json.dumps(cache_data, sort_keys=True)
        return hashlib.md5(cache_str.encode()).hexdigest()
    
    def _is_cache_valid(self, cache_key: str) -> bool:
        """Check if cache entry is still valid"""
        if cache_key not in self._cache_timestamps:
            return False
        age = time.time() - self._cache_timestamps[cache_key]
        return age < self.cache_ttl
    
    def _get_cached_result(self, cache_key: str) -> Optional[List[Dict[str, Any]]]:
        """Get cached search result"""
        if self._is_cache_valid(cache_key) and cache_key in self._search_cache:
            self._cache_hits += 1
            return self._search_cache[cache_key]
        self._cache_misses += 1
        return None
    
    def _cache_result(self, cache_key: str, result: List[Dict[str, Any]]):
        """Cache search result"""
        self._search_cache[cache_key] = result
        self._cache_timestamps[cache_key] = time.time()
        
        # Clean old cache entries (keep cache size manageable)
        if len(self._search_cache) > 1000:
            self._clean_cache()
    
    def _clean_cache(self):
        """Remove expired cache entries"""
        current_time = time.time()
        expired_keys = [
            key for key, timestamp in self._cache_timestamps.items()
            if current_time - timestamp > self.cache_ttl
        ]
        for key in expired_keys:
            self._search_cache.pop(key, None)
            self._cache_timestamps.pop(key, None)
    
    async def search(
        self,
        query: str,
        limit: int = 5,
        category: Optional[str] = None,
        use_cache: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Search the knowledge base with caching and optimization
        
        Args:
            query: Search query
            limit: Maximum number of results
            category: Optional category filter
            use_cache: Whether to use cache
            
        Returns:
            List of search results
        """
        start_time = time.time()
        
        # Check cache first
        if use_cache:
            cache_key = self._get_cache_key(query, limit, category)
            cached_result = self._get_cached_result(cache_key)
            if cached_result is not None:
                elapsed = time.time() - start_time
                self._search_times.append(elapsed)
                return cached_result
        
        if not self.collection:
            await self.initialize()
        
        try:
            # Build where clause if category specified
            where = None
            if category:
                where = {"category": category}
            
            # Optimize query by normalizing
            normalized_query = query.strip()
            
            # Use ChromaDB query with optimized parameters
            results = self.collection.query(
                query_texts=[normalized_query],
                n_results=min(limit * 2, 20),  # Fetch more for deduplication
                where=where,
                include=["documents", "metadatas", "distances"]
            )
            
            # Format and deduplicate results
            formatted_results = []
            seen_documents = set()
            
            if results['ids'] and len(results['ids'][0]) > 0:
                for i in range(len(results['ids'][0])):
                    doc_id = results['ids'][0][i]
                    content = results['documents'][0][i]
                    metadata = results['metadatas'][0][i]
                    
                    # Get original document ID (remove chunk suffix)
                    original_doc_id = doc_id.split('_chunk_')[0]
                    
                    # Deduplicate by document (keep best chunk per document)
                    if original_doc_id not in seen_documents:
                        seen_documents.add(original_doc_id)
                        formatted_results.append({
                            "id": doc_id,
                            "title": metadata.get("title", "Unknown"),
                            "content": content,
                            "category": metadata.get("category", "general"),
                            "tags": metadata.get("tags", "").split(",") if metadata.get("tags") else [],
                            "distance": results['distances'][0][i] if 'distances' in results else None,
                            "document_id": original_doc_id,
                            "chunk_index": metadata.get("chunk_index")
                        })
                    
                    # Stop when we have enough unique documents
                    if len(formatted_results) >= limit:
                        break
            
            # Sort by relevance (lower distance = better)
            formatted_results.sort(key=lambda x: x.get("distance", 1.0) if x.get("distance") is not None else 1.0)
            
            # Cache the result
            if use_cache:
                cache_key = self._get_cache_key(query, limit, category)
                self._cache_result(cache_key, formatted_results[:limit])
            
            elapsed = time.time() - start_time
            self._search_times.append(elapsed)
            
            return formatted_results[:limit]
            
        except Exception as e:
            print(f"Error searching knowledge base: {e}")
            elapsed = time.time() - start_time
            self._search_times.append(elapsed)
            return []
    
    async def batch_search(
        self,
        queries: List[str],
        limit: int = 5,
        category: Optional[str] = None
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Perform multiple searches in parallel
        
        Args:
            queries: List of search queries
            limit: Maximum number of results per query
            category: Optional category filter
            
        Returns:
            Dictionary mapping queries to results
        """
        # Use asyncio to run searches in parallel
        tasks = [self.search(query, limit, category) for query in queries]
        results = await asyncio.gather(*tasks)
        
        return dict(zip(queries, results))
    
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
        
        if chunk_document and len(content) > 1000:
            # Chunk the document
            chunks = self.chunker.chunk_text(
                text=content,
                title=title,
                metadata=base_metadata
            )
            
            if not chunks:
                chunks = [{
                    "content": content,
                    "metadata": base_metadata
                }]
            
            # Update total chunks count
            total_chunks = len(chunks)
            for chunk in chunks:
                chunk["metadata"]["total_chunks"] = total_chunks
            
            # Add all chunks in batch for better performance
            chunk_ids = [f"{doc_id}_chunk_{i}" for i in range(len(chunks))]
            chunk_contents = [chunk["content"] for chunk in chunks]
            chunk_metadatas = [chunk["metadata"] for chunk in chunks]
            
            # Batch add for performance
            self.collection.add(
                documents=chunk_contents,
                ids=chunk_ids,
                metadatas=chunk_metadatas
            )
            
            # Invalidate cache after adding document
            self._search_cache.clear()
            self._cache_timestamps.clear()
            
            # Sync to S3 after adding document
            if self.s3_storage:
                try:
                    await asyncio.get_event_loop().run_in_executor(
                        None, self.s3_storage.sync_to_s3
                    )
                except Exception as e:
                    print(f"Warning: Failed to sync to S3 after adding document: {e}")
            
            return {
                "document_id": doc_id,
                "chunks_created": total_chunks,
                "chunk_ids": chunk_ids
            }
        else:
            document_text = f"{title}\n\n{content}"
            
            self.collection.add(
                documents=[document_text],
                ids=[doc_id],
                metadatas=[base_metadata]
            )
            
            # Invalidate cache
            self._search_cache.clear()
            self._cache_timestamps.clear()
            
            # Sync to S3 after adding document
            if self.s3_storage:
                try:
                    await asyncio.get_event_loop().run_in_executor(
                        None, self.s3_storage.sync_to_s3
                    )
                except Exception as e:
                    print(f"Warning: Failed to sync to S3 after adding document: {e}")
            
            return {
                "document_id": doc_id,
                "chunks_created": 1,
                "chunk_ids": [doc_id]
            }
    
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
                # Group chunks by document_id
                documents_map = defaultdict(lambda: {"chunks": [], "metadata": {}})
                
                for i in range(len(results['ids'])):
                    doc_id = results['ids'][i]
                    metadata = results['metadatas'][i]
                    content = results['documents'][i] if results.get('documents') else ""
                    
                    original_doc_id = doc_id.split('_chunk_')[0]
                    
                    if original_doc_id == doc_id:
                        # Original document
                        documents_map[original_doc_id]["metadata"] = metadata
                        documents_map[original_doc_id]["content_preview"] = content[:200]
                    else:
                        # Chunk
                        documents_map[original_doc_id]["chunks"].append({
                            "chunk_id": doc_id,
                            "content": content[:200]
                        })
                        if not documents_map[original_doc_id]["metadata"]:
                            documents_map[original_doc_id]["metadata"] = metadata
                
                # Format results
                for doc_id, doc_data in documents_map.items():
                    formatted_results.append({
                        "id": doc_id,
                        "title": doc_data["metadata"].get("title", "Unknown"),
                        "category": doc_data["metadata"].get("category", "general"),
                        "tags": doc_data["metadata"].get("tags", "").split(",") if doc_data["metadata"].get("tags") else [],
                        "content_preview": doc_data.get("content_preview", ""),
                        "chunk_count": len(doc_data["chunks"]) + 1
                    })
            
            return formatted_results
        except Exception as e:
            print(f"Error listing documents: {e}")
            return []
    
    async def delete_document(self, document_id: str):
        """Delete a document and all its chunks"""
        if not self.collection:
            await self.initialize()
        
        try:
            # Delete main document
            try:
                self.collection.delete(ids=[document_id])
            except Exception:
                pass
            
            # Delete all chunks
            try:
                results = self.collection.get(
                    where={"document_id": document_id}
                )
                if results and results.get('ids'):
                    self.collection.delete(ids=results['ids'])
            except Exception:
                # Try pattern-based deletion
                try:
                    # Get all documents and filter
                    all_results = self.collection.get()
                    chunk_ids = [
                        doc_id for doc_id in all_results.get('ids', [])
                        if doc_id.startswith(f"{document_id}_chunk_")
                    ]
                    if chunk_ids:
                        self.collection.delete(ids=chunk_ids)
                except Exception as e:
                    print(f"Error deleting chunks: {e}")
            
            # Invalidate cache
            self._search_cache.clear()
            self._cache_timestamps.clear()
            
        except Exception as e:
            print(f"Error deleting document: {e}")
            raise
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get performance statistics"""
        if not self._search_times:
            return {
                "average_search_time": 0,
                "cache_hit_rate": 0,
                "total_searches": 0,
                "cache_hits": 0,
                "cache_misses": 0
            }
        
        return {
            "average_search_time": sum(self._search_times) / len(self._search_times),
            "min_search_time": min(self._search_times),
            "max_search_time": max(self._search_times),
            "total_searches": len(self._search_times),
            "cache_hit_rate": self._cache_hits / (self._cache_hits + self._cache_misses) if (self._cache_hits + self._cache_misses) > 0 else 0,
            "cache_hits": self._cache_hits,
            "cache_misses": self._cache_misses,
            "cache_size": len(self._search_cache)
        }
    
    def reset_performance_stats(self):
        """Reset performance statistics"""
        self._search_times.clear()
        self._cache_hits = 0
        self._cache_misses = 0
    
    async def cleanup(self):
        """Cleanup resources and sync to S3"""
        self._search_cache.clear()
        self._cache_timestamps.clear()
        
        # Sync to S3 before cleanup
        if self.s3_storage:
            try:
                await asyncio.get_event_loop().run_in_executor(
                    None, self.s3_storage.sync_to_s3
                )
            except Exception as e:
                print(f"Error syncing to S3 during cleanup: {e}")
