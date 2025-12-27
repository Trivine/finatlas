"""
Integration tests for knowledge base endpoints
"""
import pytest
import requests
import time
from test_config import TestConfig


@pytest.fixture
def sample_document():
    """Sample document for testing"""
    return {
        "title": "Test Document",
        "content": "This is a test document for integration testing. It contains some sample content about banking services.",
        "category": "general",
        "tags": ["test", "integration"]
    }


@pytest.mark.parametrize("endpoint_name,endpoint_url", TestConfig.get_endpoints())
def test_list_documents(endpoint_name, endpoint_url):
    """Test listing documents"""
    url = f"{endpoint_url}/api/knowledge-base/documents"
    response = requests.get(url, timeout=TestConfig.TIMEOUT)
    
    assert response.status_code == 200, f"List documents failed for {endpoint_name}: {response.status_code}"
    
    data = response.json()
    assert "documents" in data, f"Missing 'documents' in response from {endpoint_name}"
    assert isinstance(data["documents"], list), f"'documents' should be a list for {endpoint_name}"


@pytest.mark.parametrize("endpoint_name,endpoint_url", TestConfig.get_endpoints())
def test_upload_document(endpoint_name, endpoint_url, sample_document):
    """Test uploading a document"""
    url = f"{endpoint_url}/api/knowledge-base/upload"
    response = requests.post(url, json=sample_document, timeout=TestConfig.TIMEOUT)
    
    assert response.status_code == 200, f"Upload document failed for {endpoint_name}: {response.status_code} - {response.text}"
    
    data = response.json()
    assert "status" in data, f"Missing 'status' in response from {endpoint_name}"
    assert data["status"] == "success", f"Status is not 'success' for {endpoint_name}"
    assert "document_id" in data, f"Missing 'document_id' in response from {endpoint_name}"
    assert "chunks_created" in data, f"Missing 'chunks_created' in response from {endpoint_name}"


@pytest.mark.parametrize("endpoint_name,endpoint_url", TestConfig.get_endpoints())
def test_search_knowledge_base(endpoint_name, endpoint_url):
    """Test searching the knowledge base"""
    url = f"{endpoint_url}/api/knowledge-base/search"
    params = {"query": "banking services", "limit": 5}
    response = requests.get(url, params=params, timeout=TestConfig.TIMEOUT)
    
    assert response.status_code == 200, f"Search failed for {endpoint_name}: {response.status_code}"
    
    data = response.json()
    assert "results" in data, f"Missing 'results' in response from {endpoint_name}"
    assert isinstance(data["results"], list), f"'results' should be a list for {endpoint_name}"
    assert "count" in data, f"Missing 'count' in response from {endpoint_name}"


@pytest.mark.parametrize("endpoint_name,endpoint_url", TestConfig.get_endpoints())
def test_upload_file(endpoint_name, endpoint_url):
    """Test uploading a file"""
    url = f"{endpoint_url}/api/knowledge-base/upload-file"
    
    # Create a test file
    test_content = "This is a test file for integration testing.\n\nIt contains multiple lines of content."
    files = {
        "file": ("test_document.txt", test_content, "text/plain")
    }
    data = {
        "category": "general",
        "tags": "test,integration"
    }
    
    response = requests.post(url, files=files, data=data, timeout=TestConfig.TIMEOUT)
    
    assert response.status_code == 200, f"Upload file failed for {endpoint_name}: {response.status_code} - {response.text}"
    
    result = response.json()
    assert "status" in result, f"Missing 'status' in response from {endpoint_name}"
    assert result["status"] == "success", f"Status is not 'success' for {endpoint_name}"
    assert "document_id" in result, f"Missing 'document_id' in response from {endpoint_name}"
    assert "chunks_created" in result, f"Missing 'chunks_created' in response from {endpoint_name}"
    assert result["chunks_created"] > 0, f"Expected chunks to be created for {endpoint_name}"


@pytest.mark.parametrize("endpoint_name,endpoint_url", TestConfig.get_endpoints())
def test_upload_large_file(endpoint_name, endpoint_url):
    """Test uploading a larger file (should be chunked)"""
    url = f"{endpoint_url}/api/knowledge-base/upload-file"
    
    # Create a larger test file (simulate larger document)
    test_content = "Test content. " * 500  # ~7KB
    files = {
        "file": ("large_test_document.txt", test_content, "text/plain")
    }
    data = {
        "category": "test",
        "tags": "test,large"
    }
    
    response = requests.post(url, files=files, data=data, timeout=TestConfig.TIMEOUT * 2)
    
    assert response.status_code == 200, f"Upload large file failed for {endpoint_name}: {response.status_code} - {response.text}"
    
    result = response.json()
    assert result["status"] == "success", f"Status is not 'success' for {endpoint_name}"
    assert result["chunks_created"] > 1, f"Expected multiple chunks for large file from {endpoint_name}"


@pytest.mark.parametrize("endpoint_name,endpoint_url", TestConfig.get_endpoints())
def test_delete_document(endpoint_name, endpoint_url, sample_document):
    """Test deleting a document"""
    # First, upload a document
    upload_url = f"{endpoint_url}/api/knowledge-base/upload"
    upload_response = requests.post(upload_url, json=sample_document, timeout=TestConfig.TIMEOUT)
    
    assert upload_response.status_code == 200, f"Failed to upload document for deletion test: {upload_response.status_code}"
    document_id = upload_response.json()["document_id"]
    
    # Wait a bit for the document to be indexed
    time.sleep(2)
    
    # Now delete it
    delete_url = f"{endpoint_url}/api/knowledge-base/{document_id}"
    delete_response = requests.delete(delete_url, timeout=TestConfig.TIMEOUT)
    
    assert delete_response.status_code == 200, f"Delete document failed for {endpoint_name}: {delete_response.status_code} - {delete_response.text}"
    
    result = delete_response.json()
    assert "status" in result, f"Missing 'status' in response from {endpoint_name}"
    assert result["status"] == "success", f"Status is not 'success' for {endpoint_name}"

