# Push Code to GitHub

## Prerequisites

1. **Create GitHub Repository:**
   - Go to https://github.com/new
   - Repository name: `FinAtlas`
   - Description: "AI-powered banking support system with multi-agent architecture"
   - Choose Public or Private
   - **DO NOT** initialize with README, .gitignore, or license
   - Click "Create repository"

## Push Commands

```bash
# Check current branch
git branch

# If not on main, switch to main
git checkout -b main

# Push to GitHub
git push -u origin main
```

If you get an authentication error, you may need to:
- Use a Personal Access Token instead of password
- Set up SSH keys
- Use GitHub CLI: `gh auth login`

## Repository Structure

The repository includes:
- Backend (FastAPI)
- Frontend (React + Vite)
- Terraform infrastructure
- Deployment scripts
- Integration tests
- Documentation

## Important Files Excluded (via .gitignore)

- `.env` files
- `terraform.tfstate` files
- `node_modules/`
- `venv/`
- `.desired_count_*.txt` (stop/start script state)
- `chroma_db/` (local database)

