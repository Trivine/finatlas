#!/bin/bash
set -e

# Complete deployment script - ensures backend is fully deployed

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$SCRIPT_DIR"
ENV=${1:-dev}

echo "🚀 Completing FinAtlas deployment ($ENV environment)..."
echo ""

cd "$PROJECT_ROOT/deploy"

# Step 1: Build and push Docker image
echo "📦 Step 1: Building and pushing Docker image..."
./build_docker.sh "$ENV" us-east-1 finatlas

if [ $? -ne 0 ]; then
    echo "❌ Docker build/push failed"
    exit 1
fi

echo ""

# Step 2: Update ECS service
echo "🔄 Step 2: Updating ECS service..."
cd "$PROJECT_ROOT/terraform/envs/$ENV"

CLUSTER_NAME=$(terraform output -raw ecs_cluster_name 2>/dev/null || echo "")
SERVICE_NAME=$(terraform output -raw ecs_service_name 2>/dev/null || echo "")

if [ ! -z "$CLUSTER_NAME" ] && [ ! -z "$SERVICE_NAME" ]; then
    echo "   Cluster: $CLUSTER_NAME"
    echo "   Service: $SERVICE_NAME"
    
    aws ecs update-service \
        --cluster "$CLUSTER_NAME" \
        --service "$SERVICE_NAME" \
        --force-new-deployment \
        --no-cli-pager > /dev/null
    
    echo "✅ ECS service update initiated"
    echo "   New tasks will start with the latest Docker image"
else
    echo "⚠️  Could not get ECS service information"
    echo "   Service may not be created yet - run: terraform apply"
fi

echo ""
echo "⏳ Waiting for service to stabilize (30 seconds)..."
sleep 30

# Step 3: Check service status
echo ""
echo "📊 Step 3: Checking service status..."
if [ ! -z "$CLUSTER_NAME" ] && [ ! -z "$SERVICE_NAME" ]; then
    aws ecs describe-services \
        --cluster "$CLUSTER_NAME" \
        --services "$SERVICE_NAME" \
        --query 'services[0].{Status:status,Desired:desiredCount,Running:runningCount,Pending:pendingCount}' \
        --output table 2>&1
fi

echo ""
echo "✅ Deployment process completed!"
echo ""
echo "📝 Note: It may take 2-3 minutes for new tasks to become healthy."
echo "   Monitor with: aws ecs describe-services --cluster $CLUSTER_NAME --services $SERVICE_NAME"

