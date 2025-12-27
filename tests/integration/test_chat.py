"""
Integration tests for chat endpoint
"""
import pytest
import requests
from test_config import TestConfig


@pytest.mark.parametrize("endpoint_name,endpoint_url", TestConfig.get_endpoints())
def test_chat_endpoint(endpoint_name, endpoint_url):
    """Test chat endpoint with a simple query"""
    url = f"{endpoint_url}/api/chat"
    payload = {
        "message": "What banking services do you offer?"
    }
    
    response = requests.post(url, json=payload, timeout=TestConfig.TIMEOUT * 2)
    
    assert response.status_code == 200, f"Chat endpoint failed for {endpoint_name}: {response.status_code} - {response.text}"
    
    data = response.json()
    assert "response" in data, f"Missing 'response' in response from {endpoint_name}"
    assert len(data["response"]) > 0, f"Empty response from {endpoint_name}"
    # Check for optional fields
    if "source_documents" in data:
        assert isinstance(data["source_documents"], list), f"'source_documents' should be a list for {endpoint_name}"

