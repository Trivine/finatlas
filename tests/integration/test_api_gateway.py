"""
Specific tests for API Gateway integration
"""
import pytest
import requests
from test_config import TestConfig


@pytest.mark.skipif(not TestConfig.TEST_API_GATEWAY or not TestConfig.API_GATEWAY_URL, 
                    reason="API Gateway URL not configured")
def test_api_gateway_health():
    """Test API Gateway health endpoint"""
    url = f"{TestConfig.API_GATEWAY_URL}/health"
    response = requests.get(url, timeout=TestConfig.TIMEOUT)
    
    assert response.status_code == 200, f"API Gateway health check failed: {response.status_code} - {response.text}"
    
    data = response.json()
    assert data["status"] == "healthy", "API Gateway health check returned unhealthy status"


@pytest.mark.skipif(not TestConfig.TEST_API_GATEWAY or not TestConfig.API_GATEWAY_URL, 
                    reason="API Gateway URL not configured")
def test_api_gateway_cors():
    """Test API Gateway CORS headers"""
    url = f"{TestConfig.API_GATEWAY_URL}/health"
    response = requests.options(url, timeout=TestConfig.TIMEOUT)
    
    # OPTIONS request should succeed (CORS preflight)
    assert response.status_code in [200, 204], f"API Gateway CORS preflight failed: {response.status_code}"


@pytest.mark.skipif(not TestConfig.TEST_API_GATEWAY or not TestConfig.API_GATEWAY_URL, 
                    reason="API Gateway URL not configured")
def test_api_gateway_routing():
    """Test that API Gateway correctly routes requests"""
    # Test multiple endpoints through API Gateway
    endpoints = [
        "/health",
        "/api/knowledge-base/documents",
        "/api/knowledge-base/search?query=test&limit=5"
    ]
    
    for endpoint in endpoints:
        url = f"{TestConfig.API_GATEWAY_URL}{endpoint}"
        response = requests.get(url, timeout=TestConfig.TIMEOUT)
        
        assert response.status_code in [200, 404], \
            f"API Gateway routing failed for {endpoint}: {response.status_code}"


@pytest.mark.skipif(not TestConfig.TEST_API_GATEWAY or not TestConfig.API_GATEWAY_URL, 
                    reason="API Gateway URL not configured")
def test_api_gateway_vs_alb_consistency():
    """Test that API Gateway and ALB return consistent results"""
    if not TestConfig.ALB_URL:
        pytest.skip("ALB URL not configured for comparison")
    
    # Compare health endpoint responses
    api_gateway_url = f"{TestConfig.API_GATEWAY_URL}/health"
    alb_url = f"{TestConfig.ALB_URL}/health"
    
    api_gateway_response = requests.get(api_gateway_url, timeout=TestConfig.TIMEOUT)
    alb_response = requests.get(alb_url, timeout=TestConfig.TIMEOUT)
    
    assert api_gateway_response.status_code == 200, "API Gateway health check failed"
    assert alb_response.status_code == 200, "ALB health check failed"
    
    api_gateway_data = api_gateway_response.json()
    alb_data = alb_response.json()
    
    # Both should return healthy status
    assert api_gateway_data["status"] == "healthy"
    assert alb_data["status"] == "healthy"
    
    # Agents should be the same
    assert set(api_gateway_data.get("agents", [])) == set(alb_data.get("agents", [])), \
        "API Gateway and ALB return different agents"

