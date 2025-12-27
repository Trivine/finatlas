#!/bin/bash
set -e

# Script to start the FinAtlas application (scale ECS service to desired count)
# Usage: ./startapp.sh [dev|prod] [desired_count]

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
DESIRED_COUNT=${2:-""}

if [[ ! "$ENVIRONMENT" =~ ^(dev|prod)$ ]]; then
    echo -e "${RED}❌ Invalid environment. Use 'dev' or 'prod'${NC}"
    echo "Usage: ./startapp.sh [dev|prod] [desired_count]"
    exit 1
fi

ENV_DIR="$TERRAFORM_DIR/$ENVIRONMENT"

echo -e "${BLUE}🚀 Starting FinAtlas application (${ENVIRONMENT} environment)...${NC}"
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

# Step 2: Determine desired count
DESIRED_COUNT_FILE="$SCRIPT_DIR/.desired_count_${ENVIRONMENT}.txt"

if [ -z "$DESIRED_COUNT" ]; then
    # Try to restore from saved file, otherwise default to 1
    if [ -f "$DESIRED_COUNT_FILE" ]; then
        DESIRED_COUNT=$(cat "$DESIRED_COUNT_FILE")
        echo -e "${BLUE}📂 Restored desired count from previous state: ${DESIRED_COUNT}${NC}"
        rm -f "$DESIRED_COUNT_FILE"
    else
        DESIRED_COUNT=1
        echo -e "${BLUE}📝 Using default desired count: ${DESIRED_COUNT}${NC}"
    fi
else
    echo -e "${BLUE}📝 Using specified desired count: ${DESIRED_COUNT}${NC}"
fi

echo ""

# Step 3: Check current status
echo -e "${BLUE}🔍 Checking current service status...${NC}"
CURRENT_DESIRED=$(aws ecs describe-services \
    --cluster "$ECS_CLUSTER_NAME" \
    --services "$ECS_SERVICE_NAME" \
    --region "$AWS_REGION" \
    --query 'services[0].desiredCount' \
    --output text 2>/dev/null || echo "0")

CURRENT_RUNNING=$(aws ecs describe-services \
    --cluster "$ECS_CLUSTER_NAME" \
    --services "$ECS_SERVICE_NAME" \
    --region "$AWS_REGION" \
    --query 'services[0].runningCount' \
    --output text 2>/dev/null || echo "0")

echo "   Current desired count: ${CURRENT_DESIRED}"
echo "   Current running count: ${CURRENT_RUNNING}"
echo ""

if [ "$CURRENT_DESIRED" -eq "$DESIRED_COUNT" ] && [ "$CURRENT_RUNNING" -eq "$DESIRED_COUNT" ]; then
    echo -e "${YELLOW}⚠️  Service is already running with desired count of ${DESIRED_COUNT}${NC}"
    exit 0
fi

# Step 4: Scale up to desired count
echo -e "${BLUE}▶️  Scaling ECS service to ${DESIRED_COUNT} task(s)...${NC}"
aws ecs update-service \
    --cluster "$ECS_CLUSTER_NAME" \
    --service "$ECS_SERVICE_NAME" \
    --desired-count "$DESIRED_COUNT" \
    --region "$AWS_REGION" \
    --query 'service.{ServiceName:serviceName,DesiredCount:desiredCount,Status:status}' \
    --output json

if [ $? -eq 0 ]; then
    echo ""
    echo -e "${GREEN}✅ Service scaling initiated!${NC}"
    echo ""
    echo -e "${BLUE}⏳ Service Status:${NC}"
    echo "   - Tasks are starting (this may take 1-2 minutes)"
    echo "   - Health checks must pass before tasks are registered with ALB"
    echo ""
    echo -e "${BLUE}🔍 To check status:${NC}"
    echo "   aws ecs describe-services --cluster ${ECS_CLUSTER_NAME} --services ${ECS_SERVICE_NAME} --region ${AWS_REGION}"
    echo ""
    
    # Get URLs
    FRONTEND_URL=$(terraform output -raw frontend_url 2>/dev/null || echo "")
    ALB_URL=$(terraform output -raw alb_url 2>/dev/null || echo "")
    
    if [ ! -z "$FRONTEND_URL" ]; then
        echo -e "${GREEN}🌐 Application URLs:${NC}"
        echo "   Frontend: ${FRONTEND_URL}"
        if [ ! -z "$ALB_URL" ]; then
            echo "   Backend (ALB): ${ALB_URL}"
        fi
        echo ""
    fi
    
    echo -e "${YELLOW}📝 Note:${NC}"
    echo "   - Wait 1-2 minutes for tasks to start and become healthy"
    echo "   - To stop the service, run: ./stopapp.sh ${ENVIRONMENT}"
else
    echo -e "${RED}❌ Failed to scale up service${NC}"
    exit 1
fi

