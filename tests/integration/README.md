# Integration Tests for FinAtlas AWS Deployment

This directory contains integration tests for the FinAtlas application deployed on AWS.

## Test Structure

- `test_config.py` - Configuration for test endpoints (API Gateway, ALB)
- `test_health.py` - Health endpoint tests
- `test_knowledge_base.py` - Knowledge base CRUD operations
- `test_chat.py` - Chat endpoint tests
- `test_performance.py` - Performance and analytics tests
- `test_api_gateway.py` - Specific API Gateway integration tests
- `run_tests.sh` - Test runner script

## Prerequisites

1. Python 3.8+
2. pytest and dependencies (install with `pip install -r requirements.txt`)
3. AWS credentials configured
4. Terraform outputs available (tests read from Terraform state)

## Running Tests

### Quick Start

```bash
# Run all tests for dev environment
./tests/integration/run_tests.sh dev

# Run all tests for prod environment
./tests/integration/run_tests.sh prod
```

### Manual Configuration

You can also set environment variables and run pytest directly:

```bash
export API_GATEWAY_URL="https://your-api-gateway-url.amazonaws.com/dev"
export ALB_URL="http://your-alb-dns-name.elb.amazonaws.com"
export TEST_API_GATEWAY="true"
export TEST_ALB="true"

cd tests/integration
pytest -v
```

### Running Specific Test Suites

```bash
# Test only health endpoints
pytest test_health.py -v

# Test only knowledge base
pytest test_knowledge_base.py -v

# Test only API Gateway
pytest test_api_gateway.py -v

# Test with specific endpoint
export ALB_URL="http://your-alb-url"
export TEST_API_GATEWAY="false"
pytest test_health.py -v
```

## Test Configuration

The tests automatically detect endpoints from Terraform outputs or environment variables:

- `API_GATEWAY_URL` - API Gateway endpoint (optional)
- `ALB_URL` - ALB endpoint (optional, defaults to ALB if API Gateway not set)
- `TEST_API_GATEWAY` - Enable/disable API Gateway tests (default: true)
- `TEST_ALB` - Enable/disable ALB tests (default: true)
- `TEST_TIMEOUT` - Request timeout in seconds (default: 30)

## Test Coverage

The integration tests cover:

1. **Health Checks**
   - Health endpoint response
   - Agent availability
   - Response time

2. **Knowledge Base**
   - List documents
   - Upload documents (text)
   - Upload files
   - Search knowledge base
   - Delete documents
   - Large file chunking

3. **Chat**
   - Basic chat functionality
   - Different agent types
   - Response validation

4. **Performance**
   - Response times
   - Concurrent requests
   - Performance metrics

5. **API Gateway Specific**
   - CORS headers
   - Request routing
   - Consistency with ALB

## CI/CD Integration

These tests can be integrated into CI/CD pipelines:

```yaml
# Example GitHub Actions
- name: Run Integration Tests
  run: |
    cd tests/integration
    ./run_tests.sh dev
  env:
    AWS_ACCESS_KEY_ID: ${{ secrets.AWS_ACCESS_KEY_ID }}
    AWS_SECRET_ACCESS_KEY: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
```

## Troubleshooting

### Tests Fail with Connection Errors

- Verify AWS credentials are configured
- Check that Terraform outputs are available
- Ensure the deployment is complete and healthy

### Timeout Errors

- Increase `TEST_TIMEOUT` environment variable
- Check network connectivity to AWS endpoints
- Verify security groups allow traffic

### API Gateway Tests Skipped

- Ensure `API_GATEWAY_URL` is set
- Check that API Gateway is deployed and VPC Link is available
- Set `TEST_API_GATEWAY=true` if needed

