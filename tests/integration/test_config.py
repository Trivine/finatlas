"""
Configuration for integration tests
"""
import os
from typing import Optional


class TestConfig:
    """Configuration for integration tests"""
    
    # API Gateway URL (primary endpoint)
    API_GATEWAY_URL: Optional[str] = os.getenv("API_GATEWAY_URL")
    
    # ALB URL (direct backend access)
    ALB_URL: Optional[str] = os.getenv("ALB_URL")
    
    # Default to ALB if API Gateway not provided
    BASE_URL: str = API_GATEWAY_URL or ALB_URL or "http://localhost:8000"
    
    # Test timeout in seconds
    TIMEOUT: int = int(os.getenv("TEST_TIMEOUT", "30"))
    
    # Enable/disable specific test suites
    TEST_API_GATEWAY: bool = os.getenv("TEST_API_GATEWAY", "true").lower() == "true"
    TEST_ALB: bool = os.getenv("TEST_ALB", "true").lower() == "true"
    
    @classmethod
    def get_endpoints(cls) -> list:
        """Get list of endpoints to test"""
        endpoints = []
        if cls.TEST_ALB and cls.ALB_URL:
            endpoints.append(("ALB", cls.ALB_URL))
        if cls.TEST_API_GATEWAY and cls.API_GATEWAY_URL:
            endpoints.append(("API Gateway", cls.API_GATEWAY_URL))
        if not endpoints:
            endpoints.append(("Default", cls.BASE_URL))
        return endpoints

