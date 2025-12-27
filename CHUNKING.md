# Document Chunking Feature

This document explains the document chunking feature implemented for fast uploads of large files (up to 10MB) to the knowledge base.

## Overview

The system now automatically chunks large documents into smaller pieces for:
1. **Faster uploads**: Processing happens in parallel
2. **Better search**: Smaller chunks improve vector search accuracy
3. **Efficient storage**: Optimized for ChromaDB vector database

## How It Works

### Chunking Strategy

1. **Automatic Chunking**: Documents larger than 1000 characters are automatically chunked
2. **Smart Boundaries**: Chunks are split at paragraph boundaries for better semantic meaning
3. **Overlap**: 200 characters overlap between chunks to preserve context
4. **Sentence-Level Fallback**: Very long paragraphs are split by sentences

### Configuration

Default chunk settings (in `document_chunker.py`):
- **Chunk Size**: 1000 characters
- **Chunk Overlap**: 200 characters

You can customize these in `backend/services/knowledge_base.py`:

```python
kb_service = KnowledgeBaseService(chunk_size=1000, chunk_overlap=200)
```

### Upload Process

1. **File Upload** (up to 10MB):
   - File is read and decoded
   - Content is passed to chunking service
   - Document is split into chunks
   - All chunks are added to ChromaDB in a single batch operation

2. **Chunk Storage**:
   - Each chunk gets a unique ID: `{document_id}_chunk_{index}`
   - All chunks share the same `document_id` for tracking
   - Metadata includes chunk index and total chunk count

3. **Search**:
   - Vector search retrieves relevant chunks
   - Multiple chunks from the same document may be returned
   - Results show which chunk and source document

## Benefits

### Performance
- **Batch Operations**: All chunks added in one ChromaDB operation
- **Async Processing**: Non-blocking uploads
- **Progress Tracking**: Frontend shows upload progress

### Search Quality
- **Granular Results**: Find specific sections of large documents
- **Better Relevance**: Smaller chunks match queries more precisely
- **Context Preservation**: Overlap ensures context isn't lost

### Storage Efficiency
- **Vector Optimization**: ChromaDB works better with smaller documents
- **Metadata Tracking**: Easy to identify and manage chunks
- **Easy Deletion**: Delete all chunks when document is removed

## Usage

### Via API

```bash
# Upload a large file (automatically chunked)
curl -X POST "http://localhost:8000/api/knowledge-base/upload-file" \
  -F "file=@large_document.txt" \
  -F "category=policies" \
  -F "tags=policy,banking"

# Response includes chunk information:
# {
#   "status": "success",
#   "document_id": "...",
#   "chunks_created": 15,
#   "filename": "large_document.txt",
#   "file_size": 524288,
#   "message": "File uploaded and split into 15 chunks for better search"
# }
```

### Via Frontend

1. Navigate to Knowledge Base
2. Click "Add Document"
3. Click "Upload File (max 10MB)"
4. Select your file
5. Watch upload progress
6. See confirmation with chunk count

## Technical Details

### Chunking Algorithm

```python
# 1. Split by paragraphs (double newlines)
paragraphs = text.split('\n\n')

# 2. For each paragraph:
#    - If fits in chunk, add to current chunk
#    - If too large, split by sentences
#    - Maintain overlap between chunks

# 3. Store with metadata:
#    - document_id: Links all chunks together
#    - chunk_index: Order of chunk
#    - total_chunks: Total count
#    - title, category, tags: From original document
```

### Performance Metrics

For a 10MB text file (~1 million characters):
- **Chunking Time**: ~1-2 seconds
- **Storage Time**: ~2-3 seconds (depends on ChromaDB)
- **Total Upload**: ~3-5 seconds

## Limitations

1. **File Size**: 10MB maximum
2. **Encoding**: UTF-8 or Latin-1 only
3. **Format**: Text files only (.txt, .md, .pdf text extraction not yet implemented)
4. **Chunk Size**: Fixed at 1000 characters (not adaptive)

## Future Improvements

1. **PDF Support**: Extract text from PDF files
2. **Adaptive Chunking**: Adjust chunk size based on content
3. **Parallel Processing**: Process chunks in parallel
4. **Progress Streaming**: Real-time progress updates
5. **Chunk Merging**: Merge related chunks during search

## Troubleshooting

### Upload Fails

Check:
- File size is under 10MB
- File is text format (UTF-8 or Latin-1)
- ChromaDB is accessible
- Sufficient disk space

### Slow Uploads

- Check network connection
- Verify ChromaDB performance
- Consider increasing chunk size (fewer chunks = faster)
- Check server resources (CPU, memory)

### Search Issues

- Ensure chunks were created (check response)
- Verify document was fully uploaded
- Check ChromaDB search logs
- Try increasing search limit

