"""
Document chunking service for splitting large documents into smaller chunks
"""
from typing import List, Dict, Any
import re


class DocumentChunker:
    """Service for chunking documents for vector storage"""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """
        Initialize chunker
        
        Args:
            chunk_size: Maximum characters per chunk
            chunk_overlap: Number of characters to overlap between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def chunk_text(
        self,
        text: str,
        title: str = "",
        metadata: Dict[str, Any] = None
    ) -> List[Dict[str, Any]]:
        """
        Split text into chunks with overlap
        
        Args:
            text: Text to chunk
            title: Document title
            metadata: Additional metadata for chunks
            
        Returns:
            List of chunk dictionaries with content and metadata
        """
        if not text or len(text.strip()) == 0:
            return []
        
        metadata = metadata or {}
        chunks = []
        
        # Clean and normalize text
        text = self._clean_text(text)
        
        # Split by paragraphs first for better semantic boundaries
        paragraphs = self._split_into_paragraphs(text)
        
        current_chunk = ""
        current_length = 0
        chunk_index = 0
        
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            
            para_length = len(para)
            
            # If paragraph fits in current chunk
            if current_length + para_length <= self.chunk_size:
                current_chunk += "\n\n" + para if current_chunk else para
                current_length += para_length + 2  # +2 for newlines
            else:
                # Save current chunk if it has content
                if current_chunk:
                    chunks.append(self._create_chunk(
                        current_chunk,
                        title,
                        chunk_index,
                        metadata
                    ))
                    chunk_index += 1
                
                # If paragraph is larger than chunk_size, split it further
                if para_length > self.chunk_size:
                    # Split long paragraph by sentences
                    sentences = self._split_into_sentences(para)
                    current_chunk = ""
                    current_length = 0
                    
                    for sentence in sentences:
                        sent_length = len(sentence)
                        if current_length + sent_length <= self.chunk_size:
                            current_chunk += " " + sentence if current_chunk else sentence
                            current_length += sent_length + 1
                        else:
                            if current_chunk:
                                chunks.append(self._create_chunk(
                                    current_chunk,
                                    title,
                                    chunk_index,
                                    metadata
                                ))
                                chunk_index += 1
                            
                            # Start new chunk with overlap
                            overlap_text = self._get_overlap_text(current_chunk, self.chunk_overlap)
                            current_chunk = overlap_text + " " + sentence if overlap_text else sentence
                            current_length = len(current_chunk)
                    continue
                else:
                    # Start new chunk with overlap from previous
                    overlap_text = self._get_overlap_text(current_chunk, self.chunk_overlap)
                    current_chunk = overlap_text + "\n\n" + para if overlap_text else para
                    current_length = len(current_chunk)
        
        # Add remaining chunk
        if current_chunk:
            chunks.append(self._create_chunk(
                current_chunk,
                title,
                chunk_index,
                metadata
            ))
        
        return chunks
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove excessive newlines
        text = re.sub(r'\n{3,}', '\n\n', text)
        return text.strip()
    
    def _split_into_paragraphs(self, text: str) -> List[str]:
        """Split text into paragraphs"""
        # Split by double newlines or single newline after sentence
        paragraphs = re.split(r'\n\s*\n', text)
        return [p.strip() for p in paragraphs if p.strip()]
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        # Simple sentence splitting (can be improved with NLTK)
        sentences = re.split(r'[.!?]+\s+', text)
        if not sentences:
            return []
        result = [s.strip() + '.' for s in sentences[:-1] if s.strip()]
        if sentences[-1].strip():
            result.append(sentences[-1].strip())
        return result
    
    def _get_overlap_text(self, text: str, overlap_size: int) -> str:
        """Get last N characters for overlap"""
        if not text or len(text) <= overlap_size:
            return ""
        return text[-overlap_size:].strip()
    
    def _create_chunk(
        self,
        content: str,
        title: str,
        chunk_index: int,
        metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create a chunk dictionary"""
        chunk_metadata = {
            **metadata,
            "chunk_index": chunk_index,
            "total_chunks": None,  # Will be set after all chunks are created
            "title": title,
            "chunk_size": len(content)
        }
        
        return {
            "content": content.strip(),
            "metadata": chunk_metadata
        }
    
    def update_chunk_total_counts(self, chunks: List[Dict[str, Any]], total_count: int):
        """Update total_chunks in all chunk metadata"""
        for chunk in chunks:
            if "metadata" in chunk and "total_chunks" in chunk["metadata"]:
                chunk["metadata"]["total_chunks"] = total_count

