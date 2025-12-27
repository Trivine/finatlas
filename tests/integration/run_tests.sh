#!/bin/bash
set -e

# Integration test runner for FinAtlas AWS deployment
# Usage: ./run_tests.sh [dev|prod]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$(dirname "$SCRIPT_DIR")")"
TEST_DIR="$SCRIPT_DIR"
TERRAFORM_ENV_DIR="$PROJECT_ROOT/terraform/envs"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Get environment from argument
ENVIRONMENT=${1:-dev}

if [[ ! "$ENVIRONMENT" =~ ^(dev|prod)$ ]]; then
    echo -e "${RED}❌ Invalid environment. Use 'dev' or 'prod'${NC}"
    echo "Usage: ./run_tests.sh [dev|prod]"
    exit 1
fi

echo -e "${BLUE}🧪 Running integration tests for ${ENVIRONMENT} environment...${NC}"
echo "=================================================="
echo ""

# Step 1: Get Terraform outputs
echo -e "${BLUE}📊 Retrieving Terraform outputs...${NC}"
cd "$TERRAFORM_ENV_DIR/$ENVIRONMENT"

API_GATEWAY_URL=$(terraform output -raw api_gateway_url 2>/dev/null || echo "")
ALB_URL=$(terraform output -raw alb_url 2>/dev/null || echo "")
ALB_DNS_NAME=$(terraform output -raw alb_dns_name 2>/dev/null || echo "")

if [ -z "$ALB_DNS_NAME" ]; then
    echo -e "${RED}❌ Could not retrieve ALB DNS name from Terraform${NC}"
    exit 1
fi

if [ -z "$ALB_URL" ]; then
    ALB_URL="http://${ALB_DNS_NAME}"
fi

echo -e "${GREEN}✅ Terraform outputs retrieved${NC}"
echo "   API Gateway URL: ${API_GATEWAY_URL:-'Not configured'}"
echo "   ALB URL: ${ALB_URL}"
echo ""

# Step 2: Check if Python and pytest are available
echo -e "${BLUE}🔍 Checking prerequisites...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 not found${NC}"
    exit 1
fi

# Create virtual environment if it doesn't exist
VENV_DIR="$TEST_DIR/venv"
if [ ! -d "$VENV_DIR" ]; then
    echo -e "${BLUE}📦 Creating virtual environment...${NC}"
    python3 -m venv "$VENV_DIR"
fi

# Activate virtual environment
source "$VENV_DIR/bin/activate"

# Install test dependencies
if ! python -m pytest --version &> /dev/null; then
    echo -e "${YELLOW}⚠️  pytest not found. Installing test dependencies...${NC}"
    cd "$TEST_DIR"
    pip install -q -r requirements.txt
fi

echo -e "${GREEN}✅ Prerequisites check complete${NC}"
echo ""

# Step 3: Set environment variables and run tests
echo -e "${BLUE}🚀 Running integration tests...${NC}"
echo ""

cd "$TEST_DIR"

export API_GATEWAY_URL="$API_GATEWAY_URL"
export ALB_URL="$ALB_URL"
export TEST_API_GATEWAY=${TEST_API_GATEWAY:-"true"}
export TEST_ALB=${TEST_ALB:-"true"}
export TEST_TIMEOUT=${TEST_TIMEOUT:-"30"}

# Run pytest with verbose output (exclude environment argument)
TEST_ARGS=()
for arg in "$@"; do
    if [[ ! "$arg" =~ ^(dev|prod)$ ]]; then
        TEST_ARGS+=("$arg")
    fi
done

python3 -m pytest -v \
    --tb=short \
    --timeout=60 \
    -m "integration" \
    "$TEST_DIR" \
    "${TEST_ARGS[@]}"

TEST_EXIT_CODE=$?

echo ""
if [ $TEST_EXIT_CODE -eq 0 ]; then
    echo -e "${GREEN}✅ All integration tests passed!${NC}"
else
    echo -e "${RED}❌ Some integration tests failed${NC}"
fi

echo ""
echo -e "${BLUE}📊 Test Summary:${NC}"
echo "   Environment: ${ENVIRONMENT}"
echo "   API Gateway: ${API_GATEWAY_URL:-'Not tested'}"
echo "   ALB URL: ${ALB_URL}"
echo ""

exit $TEST_EXIT_CODE

