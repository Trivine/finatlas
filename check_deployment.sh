#!/bin/bash
set -e

# Script to check deployment status and show URLs

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV=${1:-dev}

echo "🔍 Checking FinAtlas deployment status ($ENV environment)..."
echo ""

cd "$SCRIPT_DIR/terraform/envs/$ENV"

# Check if Terraform state exists
if [ ! -f "terraform.tfstate" ] && [ ! -f ".terraform/terraform.tfstate" ]; then
    echo "❌ No Terraform state found. Deployment may not have been completed."
    echo "   Run: terraform apply"
    exit 1
fi

echo "📊 Terraform Outputs:"
echo "═══════════════════════════════════════════════════════════"
terraform output 2>&1
echo ""

# Get URLs
API_URL=$(terraform output -raw api_gateway_url 2>/dev/null || echo "")
FRONTEND_URL=$(terraform output -raw frontend_url 2>/dev/null || echo "")
ALB_DNS=$(terraform output -raw alb_dns_name 2>/dev/null || echo "")

if [ ! -z "$API_URL" ] || [ ! -z "$FRONTEND_URL" ] || [ ! -z "$ALB_DNS" ]; then
    echo ""
    echo "🌐 Application URLs:"
    echo "═══════════════════════════════════════════════════════════"
    
    if [ ! -z "$FRONTEND_URL" ]; then
        echo "Frontend (CloudFront): $FRONTEND_URL"
    fi
    
    if [ ! -z "$API_URL" ]; then
        echo "API Gateway:          $API_URL"
        echo "API Health Check:     $API_URL/health"
        echo "API Docs:             $API_URL/docs"
    fi
    
    if [ ! -z "$ALB_DNS" ]; then
        echo "ALB (Direct):         http://$ALB_DNS"
        echo "ALB Health Check:     http://$ALB_DNS/health"
    fi
    
    echo ""
fi

# Check ECS service status
echo "🔍 ECS Service Status:"
echo "═══════════════════════════════════════════════════════════"
CLUSTER_NAME=$(terraform output -raw ecs_cluster_name 2>/dev/null || echo "")
SERVICE_NAME=$(terraform output -raw ecs_service_name 2>/dev/null || echo "")

if [ ! -z "$CLUSTER_NAME" ] && [ ! -z "$SERVICE_NAME" ]; then
    aws ecs describe-services \
        --cluster "$CLUSTER_NAME" \
        --services "$SERVICE_NAME" \
        --query 'services[0].{Status:status,Desired:desiredCount,Running:runningCount,TaskDef:taskDefinition}' \
        --output table 2>&1 || echo "Could not query ECS service status"
    
    echo ""
    echo "📦 Running Tasks:"
    aws ecs list-tasks \
        --cluster "$CLUSTER_NAME" \
        --service-name "$SERVICE_NAME" \
        --query 'taskArns[*]' \
        --output table 2>&1 || echo "No tasks found"
else
    echo "ECS service information not available"
fi

echo ""

