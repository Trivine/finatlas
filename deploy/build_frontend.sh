#!/bin/bash
set -e

# Script to build React frontend for deployment

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
FRONTEND_DIR="$PROJECT_ROOT/frontend"
BUILD_DIR="$FRONTEND_DIR/dist"

echo "🏗️  Building frontend..."

# Get API Gateway URL from Terraform output (if available)
API_URL="${API_GATEWAY_URL:-http://localhost:8000}"

# Navigate to frontend directory
cd "$FRONTEND_DIR"

# Install dependencies if needed
if [ ! -d "node_modules" ]; then
    echo "📥 Installing dependencies..."
    npm install
fi

# Update API URL in environment (if using environment variables)
# For now, we'll update vite.config.js to use the API URL

# Build the frontend
echo "🔨 Building production bundle..."
npm run build

echo "✅ Frontend built successfully in: $BUILD_DIR"
echo ""
echo "Next steps:"
echo "1. Upload contents of $BUILD_DIR to S3 bucket"
echo "2. Or use: aws s3 sync $BUILD_DIR s3://your-bucket-name --delete"

