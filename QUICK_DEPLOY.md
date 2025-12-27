# Quick Deploy to AWS

## 🚀 Fastest Way to Deploy

```bash
# 1. Configure variables (one-time setup)
cd terraform/envs/dev
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars with your values

# 2. Deploy
cd ../../..
./deploy.sh dev
```

That's it! The script will handle everything.

## Prerequisites

- AWS CLI configured (`aws configure`)
- Terraform installed
- Docker installed and running

## What It Does

1. ✅ Deploys infrastructure (ECS, ALB, API Gateway, etc.)
2. ✅ Builds and pushes Docker image to ECR
3. ✅ Updates ECS service with new image
4. ✅ Builds and deploys frontend to S3
5. ✅ Invalidates CloudFront cache

## Output

After deployment, you'll get:
- API Gateway URL (for API access)
- ALB DNS name (for direct backend access)
- CloudFront URL (for frontend)
- ECR repository URL

## Need Help?

See [DEPLOY_TO_AWS.md](DEPLOY_TO_AWS.md) for detailed instructions.
