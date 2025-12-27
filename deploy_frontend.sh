#!/bin/bash
set -e

# Quick script to build and deploy frontend

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$SCRIPT_DIR"
FRONTEND_DIR="$PROJECT_ROOT/frontend"
ENV=${1:-dev}

echo "🚀 Deploying frontend to $ENV environment..."

# Get API Gateway URL
cd "$PROJECT_ROOT/terraform/envs/$ENV"
API_URL=$(terraform output -raw api_gateway_url 2>/dev/null || echo "")
S3_BUCKET=$(terraform output -raw s3_bucket_name 2>/dev/null || echo "")
CLOUDFRONT_ID=$(terraform output -raw cloudfront_distribution_id 2>/dev/null || echo "")

if [ -z "$API_URL" ] || [ -z "$S3_BUCKET" ]; then
    echo "❌ Error: Could not get API URL or S3 bucket from Terraform outputs"
    echo "   Make sure infrastructure is deployed: terraform apply"
    exit 1
fi

echo "📋 Configuration:"
echo "   API URL: $API_URL"
echo "   S3 Bucket: $S3_BUCKET"
echo ""

# Build frontend
echo "🏗️  Building frontend..."
cd "$FRONTEND_DIR"

# Create .env.production with API URL
cat > .env.production << EOF
VITE_API_URL=$API_URL
EOF

# Install dependencies if needed
if [ ! -d "node_modules" ]; then
    echo "📥 Installing dependencies..."
    npm install
fi

# Build
npm run build

if [ ! -d "dist" ]; then
    echo "❌ Build failed - dist directory not found"
    exit 1
fi

echo "✅ Frontend built successfully"
echo ""

# Deploy to S3
echo "📤 Uploading to S3..."
aws s3 sync dist/ "s3://$S3_BUCKET/" --delete --exact-timestamps

echo "✅ Files uploaded to S3"
echo ""

# Invalidate CloudFront cache
if [ ! -z "$CLOUDFRONT_ID" ]; then
    echo "🔄 Invalidating CloudFront cache..."
    aws cloudfront create-invalidation \
        --distribution-id "$CLOUDFRONT_ID" \
        --paths "/*" \
        --no-cli-pager > /dev/null
    
    echo "✅ CloudFront cache invalidated"
    echo ""
fi

# Get frontend URL
FRONTEND_URL=$(terraform output -raw frontend_url 2>/dev/null || echo "")

echo "✅ Frontend deployment complete!"
echo ""
if [ ! -z "$FRONTEND_URL" ]; then
    echo "🌐 Frontend URL: $FRONTEND_URL"
    echo ""
    echo "Note: CloudFront changes may take 2-3 minutes to propagate."
fi

