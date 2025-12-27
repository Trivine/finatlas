"""
Integration tests for performance and analytics endpoints
"""
import pytest
import requests
from test_config import TestConfig


@pytest.mark.parametrize("endpoint_name,endpoint_url", TestConfig.get_endpoints())
def test_performance_metrics(endpoint_name, endpoint_url):
    """Test performance metrics endpoint"""
    url = f"{endpoint_url}/api/analytics/performance"
    response = requests.get(url, timeout=TestConfig.TIMEOUT)
    
    assert response.status_code == 200, f"Performance metrics failed for {endpoint_name}: {response.status_code}"
    
    data = response.json()
    assert "metrics" in data or "stats" in data, f"Missing metrics/stats in response from {endpoint_name}"


@pytest.mark.parametrize("endpoint_name,endpoint_url", TestConfig.get_endpoints())
def test_response_time(endpoint_name, endpoint_url):
    """Test that health endpoint responds quickly"""
    import time
    
    url = f"{endpoint_url}/health"
    start_time = time.time()
    response = requests.get(url, timeout=TestConfig.TIMEOUT)
    end_time = time.time()
    
    response_time = end_time - start_time
    
    assert response.status_code == 200, f"Health check failed for {endpoint_name}"
    assert response_time < 5.0, f"Response time too slow for {endpoint_name}: {response_time:.2f}s"


@pytest.mark.parametrize("endpoint_name,endpoint_url", TestConfig.get_endpoints())
def test_concurrent_requests(endpoint_name, endpoint_url):
    """Test handling of concurrent requests"""
    import concurrent.futures
    import time
    
    def make_request():
        url = f"{endpoint_url}/health"
        response = requests.get(url, timeout=TestConfig.TIMEOUT)
        return response.status_code
    
    start_time = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(make_request) for _ in range(10)]
        results = [f.result() for f in concurrent.futures.as_completed(futures)]
    end_time = time.time()
    
    assert all(code == 200 for code in results), f"Some requests failed for {endpoint_name}"
    assert (end_time - start_time) < 10.0, f"Concurrent requests took too long for {endpoint_name}"

