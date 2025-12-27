#!/bin/bash
set -e

# Deployment script for container-based deployment (ECS)
# Usage: ./deploy-env.sh [dev|prod]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
BACKEND_DIR="$PROJECT_ROOT/backend"
FRONTEND_DIR="$PROJECT_ROOT/frontend"
TERRAFORM_DIR="$PROJECT_ROOT/terraform"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Get environment from argument
ENVIRONMENT=${1:-dev}

if [[ ! "$ENVIRONMENT" =~ ^(dev|prod)$ ]]; then
    echo -e "${RED}❌ Invalid environment. Use 'dev' or 'prod'${NC}"
    echo "Usage: ./deploy-env.sh [dev|prod]"
    exit 1
fi

ENV_DIR="$TERRAFORM_DIR/envs/$ENVIRONMENT"

echo "🚀 FinAtlas AWS Deployment - $ENVIRONMENT Environment (Container-based)"
echo "=================================================="
echo ""

# Check prerequisites
echo "📋 Checking prerequisites..."
command -v aws >/dev/null 2>&1 || { echo -e "${RED}❌ AWS CLI not found${NC}" >&2; exit 1; }
command -v terraform >/dev/null 2>&1 || { echo -e "${RED}❌ Terraform not found${NC}" >&2; exit 1; }
command -v docker >/dev/null 2>&1 || { echo -e "${RED}❌ Docker not found${NC}" >&2; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo -e "${RED}❌ Python 3 not found${NC}" >&2; exit 1; }
echo -e "${GREEN}✅ All prerequisites met${NC}"
echo ""

# Check AWS credentials
echo "🔐 Checking AWS credentials..."
if ! aws sts get-caller-identity >/dev/null 2>&1; then
    echo -e "${RED}❌ AWS credentials not configured. Run 'aws configure' first.${NC}"
    exit 1
fi
AWS_ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
AWS_REGION=$(aws configure get region || echo "us-east-1")
echo -e "${GREEN}✅ AWS credentials valid (Account: $AWS_ACCOUNT, Region: $AWS_REGION)${NC}"
echo ""

# Check environment directory
if [ ! -d "$ENV_DIR" ]; then
    echo -e "${RED}❌ Environment directory not found: $ENV_DIR${NC}"
    exit 1
fi

# Check terraform.tfvars
if [ ! -f "$ENV_DIR/terraform.tfvars" ]; then
    echo -e "${YELLOW}⚠️  terraform.tfvars not found in $ENV_DIR${NC}"
    if [ -f "$ENV_DIR/terraform.tfvars.example" ]; then
        echo "Creating from example..."
        cp "$ENV_DIR/terraform.tfvars.example" "$ENV_DIR/terraform.tfvars"
        echo -e "${YELLOW}⚠️  Please edit $ENV_DIR/terraform.tfvars with your values${NC}"
        echo "Press Enter to continue after editing..."
        read
    else
        echo -e "${RED}❌ terraform.tfvars.example not found${NC}"
        exit 1
    fi
fi

# Step 1: Initialize Terraform
echo "⚙️  Step 1: Initializing Terraform for $ENVIRONMENT environment..."
cd "$ENV_DIR"

# For production, check if S3 backend is configured
if [ "$ENVIRONMENT" = "prod" ]; then
    echo -e "${YELLOW}⚠️  Production environment detected${NC}"
    echo "For production, it's recommended to use S3 backend for Terraform state."
    echo ""
fi

terraform init

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Terraform initialization failed${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Terraform initialized${NC}"
echo ""

# Step 2: Plan deployment
echo "📋 Step 2: Creating Terraform plan..."
terraform plan -out=tfplan

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Terraform plan failed${NC}"
    exit 1
fi
echo ""

# Step 3: Apply Terraform
echo "🚀 Step 3: Deploying infrastructure..."
echo -e "${YELLOW}This will create/update AWS resources for $ENVIRONMENT environment. Continue? (yes/no)${NC}"
read -r response
if [[ ! "$response" =~ ^[Yy][Ee][Ss]$ ]]; then
    echo "Deployment cancelled."
    exit 0
fi

terraform apply tfplan

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Terraform apply failed${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Infrastructure deployed${NC}"
echo ""

# Step 4: Get outputs
echo "📊 Step 4: Getting deployment outputs..."
ECR_URI=$(terraform output -raw ecr_repository_url 2>/dev/null || echo "")
API_URL=$(terraform output -raw api_gateway_url 2>/dev/null || echo "")
S3_BUCKET=$(terraform output -raw s3_bucket_name 2>/dev/null || echo "")
CLOUDFRONT_URL=$(terraform output -raw frontend_url 2>/dev/null || echo "")

if [ -z "$ECR_URI" ]; then
    echo -e "${RED}❌ Failed to get ECR repository URL${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Deployment outputs retrieved${NC}"
echo ""

# Step 5: Build and push Docker image
echo "🐳 Step 5: Building and pushing Docker image..."
cd "$SCRIPT_DIR"
./build_docker.sh "$ENVIRONMENT" "$AWS_REGION" "finatlas"

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Docker build/push failed${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Docker image built and pushed${NC}"
echo ""

# Step 6: Force ECS service update (to use new image)
echo "🔄 Step 6: Updating ECS service..."
ECS_SERVICE=$(terraform output -raw ecs_service_name 2>/dev/null || echo "")
ECS_CLUSTER=$(terraform output -raw ecs_cluster_name 2>/dev/null || echo "")

if [ ! -z "$ECS_SERVICE" ] && [ ! -z "$ECS_CLUSTER" ]; then
    aws ecs update-service \
        --cluster "$ECS_CLUSTER" \
        --service "$ECS_SERVICE" \
        --force-new-deployment \
        --region "$AWS_REGION" \
        --no-cli-pager > /dev/null
    
    echo -e "${GREEN}✅ ECS service update initiated${NC}"
    echo "   Service will be updated with the new Docker image"
fi
echo ""

# Step 7: Build frontend
echo "🏗️  Step 7: Building frontend..."
cd "$FRONTEND_DIR"
if [ ! -d "node_modules" ]; then
    echo "📥 Installing frontend dependencies..."
    npm install
fi

# Create .env.production with API URL
cat > .env.production << EOF
VITE_API_URL=$API_URL
EOF

npm run build

if [ ! -d "dist" ]; then
    echo -e "${RED}❌ Frontend build failed${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Frontend built${NC}"
echo ""

# Step 8: Deploy frontend to S3
if [ ! -z "$S3_BUCKET" ]; then
    echo "📤 Step 8: Deploying frontend to S3..."
    aws s3 sync dist/ "s3://$S3_BUCKET" --delete --exact-timestamps

    if [ $? -ne 0 ]; then
        echo -e "${RED}❌ Frontend deployment failed${NC}"
        exit 1
    fi

    echo -e "${GREEN}✅ Frontend deployed to S3${NC}"
    echo ""
fi

# Step 9: Invalidate CloudFront cache
if [ ! -z "$CLOUDFRONT_URL" ]; then
    echo "🔄 Step 9: Invalidating CloudFront cache..."
    CLOUDFRONT_ID=$(terraform output -raw cloudfront_distribution_id 2>/dev/null || echo "")
    if [ ! -z "$CLOUDFRONT_ID" ]; then
        aws cloudfront create-invalidation \
            --distribution-id "$CLOUDFRONT_ID" \
            --paths "/*" \
            --no-cli-pager > /dev/null
        echo -e "${GREEN}✅ CloudFront cache invalidated${NC}"
    fi
    echo ""
fi

# Final summary
echo "=================================================="
echo -e "${GREEN}✅ Deployment Complete! ($ENVIRONMENT environment)${NC}"
echo "=================================================="
echo ""
echo "📊 Deployment Summary:"
echo "  Environment: $ENVIRONMENT"
echo "  API Gateway URL: $API_URL"
echo "  ALB DNS: $(terraform output -raw alb_dns_name 2>/dev/null || echo 'N/A')"
echo "  Frontend URL: $CLOUDFRONT_URL"
echo "  ECR Repository: $ECR_URI"
echo "  S3 Bucket: $S3_BUCKET"
echo ""
echo "🔗 Access your application:"
echo "  Frontend: $CLOUDFRONT_URL"
echo "  API Docs: $API_URL/docs"
echo ""
echo "📝 Next Steps:"
echo "  1. Test the API: curl $API_URL/health"
echo "  2. Open the frontend: $CLOUDFRONT_URL"
echo "  3. Check ECS service status in AWS Console"
echo "  4. Monitor CloudWatch logs for ECS tasks"
echo ""
