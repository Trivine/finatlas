#!/bin/bash
set -e

# Script to deploy frontend to S3 after Terraform deployment

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
TERRAFORM_DIR="$PROJECT_ROOT/terraform"
FRONTEND_DIR="$PROJECT_ROOT/frontend"

echo "🚀 Deploying frontend to S3..."

# Check if Terraform has been run
if [ ! -d "$TERRAFORM_DIR/.terraform" ]; then
    echo "❌ Error: Terraform not initialized. Run 'terraform init' first."
    exit 1
fi

# Get S3 bucket name from Terraform
cd "$TERRAFORM_DIR"
S3_BUCKET=$(terraform output -raw s3_bucket_name 2>/dev/null || echo "")

if [ -z "$S3_BUCKET" ]; then
    echo "❌ Error: S3 bucket not found. Run 'terraform apply' first."
    exit 1
fi

# Get API Gateway URL
API_URL=$(terraform output -raw api_gateway_url 2>/dev/null || echo "")

if [ -z "$API_URL" ]; then
    echo "⚠️  Warning: API Gateway URL not found. Frontend may not work correctly."
fi

# Build frontend with API URL
cd "$FRONTEND_DIR"
if [ ! -z "$API_URL" ]; then
    echo "📝 Using API Gateway URL: $API_URL"
    export VITE_API_URL="$API_URL"
fi

if [ ! -d "dist" ]; then
    echo "🏗️  Building frontend..."
    npm run build
fi

# Sync to S3
echo "📤 Uploading to S3 bucket: $S3_BUCKET"
aws s3 sync dist/ "s3://$S3_BUCKET" --delete --exact-timestamps

# Invalidate CloudFront cache
CLOUDFRONT_ID=$(cd "$TERRAFORM_DIR" && terraform output -raw cloudfront_distribution_id 2>/dev/null || echo "")
if [ ! -z "$CLOUDFRONT_ID" ]; then
    echo "🔄 Invalidating CloudFront cache..."
    aws cloudfront create-invalidation \
        --distribution-id "$CLOUDFRONT_ID" \
        --paths "/*" \
        --no-cli-pager > /dev/null
fi

echo "✅ Frontend deployed successfully!"
echo ""
echo "Frontend URL: $(cd "$TERRAFORM_DIR" && terraform output -raw frontend_url)"

