#!/bin/bash
set -e

# Main deployment script for FinAtlas to AWS
# Usage: ./deploy.sh [dev|prod] [options]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Default values
ENVIRONMENT=${1:-dev}
SKIP_BUILD=${SKIP_BUILD:-false}

# Help function
show_help() {
    cat << EOF
FinAtlas AWS Deployment Script

Usage: ./deploy.sh [ENVIRONMENT] [OPTIONS]

Arguments:
  ENVIRONMENT    Deployment environment (dev|prod) [default: dev]

Options:
  -h, --help     Show this help message
  --skip-build   Skip Docker build (use existing image)
  --skip-frontend Skip frontend deployment

Examples:
  ./deploy.sh dev                # Deploy to development
  ./deploy.sh prod               # Deploy to production
  ./deploy.sh dev --skip-build   # Deploy without rebuilding Docker image

EOF
}

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -h|--help)
            show_help
            exit 0
            ;;
        --skip-build)
            SKIP_BUILD=true
            shift
            ;;
        --skip-frontend)
            SKIP_FRONTEND=true
            shift
            ;;
        dev|prod)
            ENVIRONMENT=$1
            shift
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            show_help
            exit 1
            ;;
    esac
done

# Validate environment
if [[ ! "$ENVIRONMENT" =~ ^(dev|prod)$ ]]; then
    echo -e "${RED}❌ Invalid environment: $ENVIRONMENT${NC}"
    echo "Valid environments: dev, prod"
    exit 1
fi

echo -e "${BLUE}╔═══════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║     FinAtlas AWS Deployment - $ENVIRONMENT Environment      ║${NC}"
echo -e "${BLUE}╚═══════════════════════════════════════════════════════════╝${NC}"
echo ""

# Run the deployment script
cd "$SCRIPT_DIR/deploy"
export SKIP_BUILD SKIP_FRONTEND
./deploy-env.sh "$ENVIRONMENT"

