#!/bin/bash
set -e

# Script to stop the FinAtlas application (scale ECS service to 0 to save costs)
# Usage: ./stopapp.sh [dev|prod]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TERRAFORM_DIR="$SCRIPT_DIR/terraform/envs"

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
    echo "Usage: ./stopapp.sh [dev|prod]"
    exit 1
fi

ENV_DIR="$TERRAFORM_DIR/$ENVIRONMENT"

echo -e "${BLUE}🛑 Stopping FinAtlas application (${ENVIRONMENT} environment)...${NC}"
echo "=================================================="
echo ""

# Step 1: Get Terraform outputs
echo -e "${BLUE}📊 Retrieving Terraform outputs...${NC}"
cd "$ENV_DIR"

ECS_CLUSTER_NAME=$(terraform output -raw ecs_cluster_name 2>/dev/null || echo "")
ECS_SERVICE_NAME=$(terraform output -raw ecs_service_name 2>/dev/null || echo "")
AWS_REGION=$(terraform output -raw aws_region 2>/dev/null || echo "us-east-1")

if [ -z "$ECS_CLUSTER_NAME" ] || [ -z "$ECS_SERVICE_NAME" ]; then
    echo -e "${RED}❌ Could not retrieve ECS cluster or service name from Terraform${NC}"
    echo "   Make sure infrastructure is deployed: terraform apply"
    exit 1
fi

echo -e "${GREEN}✅ Terraform outputs retrieved${NC}"
echo "   ECS Cluster: ${ECS_CLUSTER_NAME}"
echo "   ECS Service: ${ECS_SERVICE_NAME}"
echo "   AWS Region: ${AWS_REGION}"
echo ""

# Step 2: Get current desired count
echo -e "${BLUE}🔍 Checking current service status...${NC}"
CURRENT_DESIRED=$(aws ecs describe-services \
    --cluster "$ECS_CLUSTER_NAME" \
    --services "$ECS_SERVICE_NAME" \
    --region "$AWS_REGION" \
    --query 'services[0].desiredCount' \
    --output text 2>/dev/null || echo "0")

echo "   Current desired count: ${CURRENT_DESIRED}"
echo ""

if [ "$CURRENT_DESIRED" -eq 0 ]; then
    echo -e "${YELLOW}⚠️  Service is already stopped (desired count is 0)${NC}"
    exit 0
fi

# Step 3: Save current desired count to file (for restoration later)
DESIRED_COUNT_FILE="$SCRIPT_DIR/.desired_count_${ENVIRONMENT}.txt"
echo "$CURRENT_DESIRED" > "$DESIRED_COUNT_FILE"
echo -e "${BLUE}💾 Saved current desired count (${CURRENT_DESIRED}) for later restoration${NC}"
echo ""

# Step 4: Scale down to 0
echo -e "${BLUE}⏹️  Scaling ECS service to 0 tasks...${NC}"
aws ecs update-service \
    --cluster "$ECS_CLUSTER_NAME" \
    --service "$ECS_SERVICE_NAME" \
    --desired-count 0 \
    --region "$AWS_REGION" \
    --query 'service.{ServiceName:serviceName,DesiredCount:desiredCount,Status:status}' \
    --output json

if [ $? -eq 0 ]; then
    echo ""
    echo -e "${GREEN}✅ Service scaled down successfully!${NC}"
    echo ""
    echo -e "${YELLOW}📝 Note:${NC}"
    echo "   - Running tasks will be stopped (may take a few minutes)"
    echo "   - To start the service again, run: ./startapp.sh ${ENVIRONMENT}"
    echo "   - Original desired count (${CURRENT_DESIRED}) saved to: ${DESIRED_COUNT_FILE}"
    echo ""
    echo -e "${BLUE}💰 Cost Savings:${NC}"
    echo "   - ECS Fargate tasks: Stopped (no compute charges)"
    echo "   - ALB, CloudFront, DynamoDB, S3: Still running (minimal cost)"
else
    echo -e "${RED}❌ Failed to scale down service${NC}"
    exit 1
fi

