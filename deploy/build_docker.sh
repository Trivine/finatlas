#!/bin/bash
set -e

# Script to build and push Docker image to ECR

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
BACKEND_DIR="$PROJECT_ROOT/backend"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Get environment from argument or default to dev
ENVIRONMENT=${1:-dev}
AWS_REGION=${2:-us-east-1}
PROJECT_NAME=${3:-finatlas}

echo "🐳 Building Docker image for $ENVIRONMENT environment..."

# Check prerequisites
command -v docker >/dev/null 2>&1 || { echo -e "${RED}❌ Docker not found${NC}" >&2; exit 1; }
command -v aws >/dev/null 2>&1 || { echo -e "${RED}❌ AWS CLI not found${NC}" >&2; exit 1; }

# Get ECR repository name
ECR_REPO="${PROJECT_NAME}-${ENVIRONMENT}-backend"
ECR_URI=$(aws ecr describe-repositories --repository-names "$ECR_REPO" --region "$AWS_REGION" --query 'repositories[0].repositoryUri' --output text 2>/dev/null || echo "")

if [ -z "$ECR_URI" ]; then
    echo -e "${YELLOW}⚠️  ECR repository not found. It will be created by Terraform.${NC}"
    echo "Please run 'terraform apply' first to create the ECR repository."
    exit 1
fi

echo "📍 ECR Repository: $ECR_URI"

# Login to ECR
echo "🔐 Logging into ECR..."
aws ecr get-login-password --region "$AWS_REGION" | docker login --username AWS --password-stdin "$ECR_URI"

# Build Docker image for Linux x86_64 platform (ECS Fargate requirement)
echo "🔨 Building Docker image for linux/amd64 platform..."
cd "$BACKEND_DIR"
docker build --platform linux/amd64 -t "$ECR_REPO:latest" .

# Tag image
docker tag "$ECR_REPO:latest" "$ECR_URI:latest"

# Push image
echo "📤 Pushing image to ECR..."
docker push "$ECR_URI:latest"

echo -e "${GREEN}✅ Docker image built and pushed successfully!${NC}"
echo ""
echo "Image: $ECR_URI:latest"
echo ""
echo "Next steps:"
echo "1. Update ECS service to use the new image"
echo "2. Or run: terraform apply (if using Terraform to manage service updates)"

