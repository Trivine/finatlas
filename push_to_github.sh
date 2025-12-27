#!/bin/bash
set -e

# Script to push FinAtlas code to GitHub
# Usage: ./push_to_github.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🚀 Pushing FinAtlas to GitHub...${NC}"
echo "=================================================="
echo ""

# Check if repository exists
cd "$SCRIPT_DIR"
REMOTE_URL=$(git remote get-url origin 2>/dev/null || echo "")

if [ -z "$REMOTE_URL" ]; then
    echo -e "${RED}❌ Git remote not configured${NC}"
    echo "Run: git remote add origin https://github.com/Trivine/FinAtlas.git"
    exit 1
fi

echo -e "${GREEN}✅ Remote configured: ${REMOTE_URL}${NC}"
echo ""

# Check if repository exists on GitHub
REPO_NAME=$(echo "$REMOTE_URL" | sed -E 's|.*github.com[:/]([^/]+)/([^/]+)\.git|\2|')
OWNER=$(echo "$REMOTE_URL" | sed -E 's|.*github.com[:/]([^/]+)/([^/]+)\.git|\1|')

echo -e "${BLUE}📋 Repository: ${OWNER}/${REPO_NAME}${NC}"
echo ""

# Check current branch
CURRENT_BRANCH=$(git branch --show-current)
echo -e "${BLUE}📍 Current branch: ${CURRENT_BRANCH}${NC}"
echo ""

# Check if there are uncommitted changes
if ! git diff-index --quiet HEAD --; then
    echo -e "${YELLOW}⚠️  You have uncommitted changes${NC}"
    echo "Would you like to commit them first? (y/n)"
    read -r response
    if [[ "$response" =~ ^[Yy]$ ]]; then
        echo "Enter commit message:"
        read -r commit_msg
        git add -A
        git commit -m "$commit_msg"
    else
        echo -e "${RED}❌ Please commit or stash changes before pushing${NC}"
        exit 1
    fi
fi

# Attempt to push
echo -e "${BLUE}⬆️  Pushing to GitHub...${NC}"
if git push -u origin "$CURRENT_BRANCH"; then
    echo ""
    echo -e "${GREEN}✅ Successfully pushed to GitHub!${NC}"
    echo ""
    echo -e "${BLUE}🌐 Repository URL:${NC}"
    echo "   https://github.com/${OWNER}/${REPO_NAME}"
else
    echo ""
    echo -e "${RED}❌ Push failed${NC}"
    echo ""
    echo -e "${YELLOW}Possible issues:${NC}"
    echo "1. Repository doesn't exist on GitHub - create it first at:"
    echo "   https://github.com/new"
    echo ""
    echo "2. Authentication failed - use Personal Access Token:"
    echo "   https://github.com/settings/tokens"
    echo ""
    echo "3. Permission denied - check repository access"
    exit 1
fi

