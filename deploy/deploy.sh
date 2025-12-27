#!/bin/bash
set -e

# Comprehensive deployment script for FinAtlas to AWS
# This script handles the entire deployment process

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
BACKEND_DIR="$PROJECT_ROOT/backend"
FRONTEND_DIR="$PROJECT_ROOT/frontend"
TERRAFORM_DIR="$PROJECT_ROOT/terraform"

echo "🚀 FinAtlas AWS Deployment Script"
echo "=================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check prerequisites
echo "📋 Checking prerequisites..."

command -v aws >/dev/null 2>&1 || { echo -e "${RED}❌ AWS CLI not found. Please install it first.${NC}" >&2; exit 1; }
command -v terraform >/dev/null 2>&1 || { echo -e "${RED}❌ Terraform not found. Please install it first.${NC}" >&2; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo -e "${RED}❌ Python 3 not found. Please install it first.${NC}" >&2; exit 1; }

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

# Step 1: Package Lambda function
echo "📦 Step 1: Packaging Lambda function..."
cd "$SCRIPT_DIR"
if [ ! -f "package_lambda.sh" ]; then
    echo -e "${RED}❌ package_lambda.sh not found${NC}"
    exit 1
fi
chmod +x package_lambda.sh
./package_lambda.sh

if [ ! -f "lambda_backend.zip" ]; then
    echo -e "${RED}❌ Lambda package creation failed${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Lambda package created${NC}"
echo ""

# Step 2: Build frontend
echo "🏗️  Step 2: Building frontend..."
cd "$FRONTEND_DIR"
if [ ! -d "node_modules" ]; then
    echo "📥 Installing frontend dependencies..."
    npm install
fi

# Build frontend (we'll deploy it after getting the API URL from Terraform)
npm run build

if [ ! -d "dist" ]; then
    echo -e "${RED}❌ Frontend build failed${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Frontend built${NC}"
echo ""

# Step 3: Configure Terraform
echo "⚙️  Step 3: Configuring Terraform..."
cd "$TERRAFORM_DIR"

if [ ! -f "terraform.tfvars" ]; then
    echo -e "${YELLOW}⚠️  terraform.tfvars not found. Creating from example...${NC}"
    if [ -f "terraform.tfvars.example" ]; then
        cp terraform.tfvars.example terraform.tfvars
        echo -e "${YELLOW}⚠️  Please edit terraform.tfvars with your values before continuing${NC}"
        echo "Press Enter to continue after editing terraform.tfvars..."
        read
    else
        echo -e "${RED}❌ terraform.tfvars.example not found${NC}"
        exit 1
    fi
fi

# Initialize Terraform
echo "🔧 Initializing Terraform..."
terraform init

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Terraform initialization failed${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Terraform initialized${NC}"
echo ""

# Step 4: Plan deployment
echo "📋 Step 4: Creating Terraform plan..."
terraform plan -out=tfplan

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Terraform plan failed${NC}"
    exit 1
fi
echo ""

# Step 5: Apply Terraform
echo "🚀 Step 5: Deploying infrastructure..."
echo -e "${YELLOW}This will create AWS resources. Continue? (yes/no)${NC}"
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

# Step 6: Get outputs
echo "📊 Step 6: Getting deployment outputs..."
API_URL=$(terraform output -raw api_gateway_url 2>/dev/null || echo "")
S3_BUCKET=$(terraform output -raw s3_bucket_name 2>/dev/null || echo "")
CLOUDFRONT_URL=$(terraform output -raw frontend_url 2>/dev/null || echo "")

if [ -z "$API_URL" ] || [ -z "$S3_BUCKET" ]; then
    echo -e "${RED}❌ Failed to get deployment outputs${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Deployment outputs retrieved${NC}"
echo ""

# Step 7: Update frontend with API URL
echo "🔄 Step 7: Updating frontend configuration..."
cd "$FRONTEND_DIR"

# Create .env.production with API URL
cat > .env.production << EOF
VITE_API_URL=$API_URL
EOF

# Rebuild frontend with API URL
npm run build

echo -e "${GREEN}✅ Frontend reconfigured${NC}"
echo ""

# Step 8: Deploy frontend to S3
echo "📤 Step 8: Deploying frontend to S3..."
aws s3 sync dist/ "s3://$S3_BUCKET" --delete --exact-timestamps

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Frontend deployment failed${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Frontend deployed to S3${NC}"
echo ""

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
echo "=================================="
echo -e "${GREEN}✅ Deployment Complete!${NC}"
echo "=================================="
echo ""
echo "📊 Deployment Summary:"
echo "  API Gateway URL: $API_URL"
echo "  Frontend URL: $CLOUDFRONT_URL"
echo "  S3 Bucket: $S3_BUCKET"
echo ""
echo "🔗 Access your application:"
echo "  Frontend: $CLOUDFRONT_URL"
echo "  API Docs: $API_URL/docs"
echo ""
echo "📝 Next Steps:"
echo "  1. Test the API: curl $API_URL/health"
echo "  2. Open the frontend: $CLOUDFRONT_URL"
echo "  3. Check CloudWatch logs for Lambda function"
echo "  4. Monitor performance in Analytics dashboard"
echo ""

