#!/bin/bash
set -e

# Script to check if all services are ready before running integration tests
# Usage: ./check_services.sh [dev|prod]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$(dirname "$SCRIPT_DIR")")"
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
    exit 1
fi

echo -e "${BLUE}🔍 Checking service readiness for ${ENVIRONMENT} environment...${NC}"
echo "=================================================="
echo ""

cd "$TERRAFORM_ENV_DIR/$ENVIRONMENT"

# Get endpoints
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

# Function to check endpoint health
check_endpoint() {
    local name=$1
    local url=$2
    local max_attempts=${3:-10}
    local attempt=1
    
    echo -e "${BLUE}Checking ${name}...${NC}"
    
    while [ $attempt -le $max_attempts ]; do
        if curl -s -f -m 5 "${url}/health" > /dev/null 2>&1; then
            echo -e "${GREEN}✅ ${name} is ready${NC}"
            return 0
        fi
        
        if [ $attempt -lt $max_attempts ]; then
            echo -e "${YELLOW}⏳ ${name} not ready yet (attempt ${attempt}/${max_attempts})...${NC}"
            sleep 5
        fi
        attempt=$((attempt + 1))
    done
    
    echo -e "${RED}❌ ${name} is not ready after ${max_attempts} attempts${NC}"
    return 1
}

# Check services
ALL_READY=true

# Check ALB
if ! check_endpoint "ALB" "$ALB_URL" 15; then
    ALL_READY=false
fi

# Check API Gateway (if configured)
if [ -n "$API_GATEWAY_URL" ]; then
    if ! check_endpoint "API Gateway" "$API_GATEWAY_URL" 20; then
        ALL_READY=false
        echo -e "${YELLOW}⚠️  API Gateway not ready - this is normal if VPC Link is still provisioning${NC}"
    fi
fi

echo ""
if [ "$ALL_READY" = true ]; then
    echo -e "${GREEN}✅ All services are ready!${NC}"
    echo ""
    echo "Endpoints:"
    echo "  ALB: ${ALB_URL}"
    [ -n "$API_GATEWAY_URL" ] && echo "  API Gateway: ${API_GATEWAY_URL}"
    exit 0
else
    echo -e "${YELLOW}⚠️  Some services may not be fully ready${NC}"
    echo "You can still run tests, but some may fail"
    exit 1
fi

