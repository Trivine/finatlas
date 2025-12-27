"""
Integration tests for health endpoint
"""
import pytest
import requests
from test_config import TestConfig


@pytest.mark.parametrize("endpoint_name,endpoint_url", TestConfig.get_endpoints())
def test_health_endpoint(endpoint_name, endpoint_url):
    """Test health endpoint"""
    url = f"{endpoint_url}/health"
    response = requests.get(url, timeout=TestConfig.TIMEOUT)
    
    assert response.status_code == 200, f"Health check failed for {endpoint_name}: {response.status_code}"
    
    data = response.json()
    assert "status" in data, f"Missing 'status' in response from {endpoint_name}"
    assert data["status"] == "healthy", f"Status is not 'healthy' for {endpoint_name}"
    assert "agents" in data, f"Missing 'agents' in response from {endpoint_name}"
    assert len(data["agents"]) > 0, f"No agents found in response from {endpoint_name}"


@pytest.mark.parametrize("endpoint_name,endpoint_url", TestConfig.get_endpoints())
def test_health_endpoint_agents(endpoint_name, endpoint_url):
    """Test that health endpoint returns expected agents"""
    url = f"{endpoint_url}/health"
    response = requests.get(url, timeout=TestConfig.TIMEOUT)
    
    assert response.status_code == 200
    data = response.json()
    
    expected_agents = ["customer_support", "compliance", "loan", "financial_guidance"]
    for agent in expected_agents:
        assert agent in data["agents"], f"Agent '{agent}' not found in response from {endpoint_name}"

