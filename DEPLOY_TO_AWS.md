# Deploy FinAtlas to AWS

This guide explains how to deploy the FinAtlas application to AWS using the provided deployment scripts.

## 🚀 Quick Start

### Option 1: Simple Deployment Script (Recommended)

```bash
# From project root
./deploy.sh dev

# Or for production
./deploy.sh prod
```

### Option 2: Interactive Script

```bash
cd deploy
./deploy-aws.sh
```

### Option 3: Direct Environment Script

```bash
cd deploy
./deploy-env.sh dev
```

## 📋 Prerequisites

Before deploying, ensure you have:

1. **AWS CLI** installed and configured
   ```bash
   aws --version
   aws configure
   ```

2. **Terraform** installed (v1.0+)
   ```bash
   terraform --version
   ```

3. **Docker** installed and running
   ```bash
   docker --version
   docker ps
   ```

4. **Terraform variables configured**
   ```bash
   cd terraform/envs/dev
   cp terraform.tfvars.example terraform.tfvars
   # Edit terraform.tfvars with your values
   ```

## ⚙️ Configuration

### Development Environment

1. **Configure variables**:
   ```bash
   cd terraform/envs/dev
   cp terraform.tfvars.example terraform.tfvars
   ```

2. **Edit `terraform.tfvars`**:
   ```hcl
   project_name = "finatlas"
   environment  = "dev"
   aws_region   = "us-east-1"
   
   # ECS Configuration
   cpu           = 512
   memory        = 1024
   desired_count = 1
   
   # Ollama Configuration
   ollama_base_url = "http://your-ollama-instance:11434"
   
   # VPC (optional - uses default VPC if not specified)
   # IMPORTANT: Default VPC must have at least 2 subnets in different AZs
   # vpc_id = ""
   # vpc_subnet_ids = []
   
   secret_key = "your-secret-key"
   ```

### Production Environment

1. **Configure variables**:
   ```bash
   cd terraform/envs/prod
   cp terraform.tfvars.example terraform.tfvars
   ```

2. **Edit `terraform.tfvars`** with production values (see `terraform.tfvars.example`)

3. **Set up S3 backend** (recommended for production):
   ```bash
   terraform init \
     -backend-config="bucket=your-terraform-state-bucket" \
     -backend-config="key=finatlas/prod/terraform.tfstate" \
     -backend-config="region=us-east-1" \
     -backend-config="dynamodb_table=terraform-state-lock"
   ```

## 📦 Deployment Steps

The deployment script automatically performs these steps:

1. ✅ **Check prerequisites** - AWS CLI, Terraform, Docker
2. ✅ **Validate AWS credentials** - Ensure you're logged in
3. ✅ **Initialize Terraform** - Download providers and modules
4. ✅ **Plan deployment** - Show what will be created/updated
5. ✅ **Deploy infrastructure** - Create/update AWS resources
6. ✅ **Build Docker image** - Build backend container image
7. ✅ **Push to ECR** - Upload image to Amazon ECR
8. ✅ **Update ECS service** - Deploy new container image
9. ✅ **Build frontend** - Compile React application
10. ✅ **Deploy frontend** - Upload to S3
11. ✅ **Invalidate CloudFront** - Clear CDN cache

## 🎯 Deployment Options

### Deploy to Development

```bash
./deploy.sh dev
```

### Deploy to Production

```bash
./deploy.sh prod
```

### Skip Docker Build (Use Existing Image)

```bash
SKIP_BUILD=true ./deploy.sh dev
```

### Skip Frontend Deployment

```bash
SKIP_FRONTEND=true ./deploy.sh dev
```

## 📊 What Gets Deployed

### AWS Resources Created

1. **ECS Cluster** - Container orchestration
2. **ECR Repository** - Docker image storage
3. **ECS Fargate Service** - Running containers
4. **Application Load Balancer (ALB)** - Traffic routing
5. **API Gateway** - HTTP API endpoint (optional)
6. **DynamoDB Table** - Knowledge base storage
7. **S3 Bucket** - Frontend static files
8. **CloudFront Distribution** - CDN for frontend
9. **IAM Roles & Policies** - Security permissions
10. **CloudWatch Log Groups** - Logging

## 🔍 Verification

After deployment, verify:

1. **Check ECS Service Status**:
   ```bash
   aws ecs describe-services \
     --cluster finatlas-dev-cluster \
     --services finatlas-dev-backend \
     --query 'services[0].{Status:status,Desired:desiredCount,Running:runningCount}'
   ```

2. **Check ECS Tasks**:
   ```bash
   aws ecs list-tasks \
     --cluster finatlas-dev-cluster \
     --service-name finatlas-dev-backend
   ```

3. **Test API**:
   ```bash
   # Get API URL from Terraform outputs
   cd terraform/envs/dev
   API_URL=$(terraform output -raw api_gateway_url)
   curl $API_URL/health
   ```

4. **View Logs**:
   ```bash
   aws logs tail /ecs/finatlas-dev-backend --follow
   ```

## 🔄 Updating the Application

To update after code changes:

```bash
# Just redeploy (will rebuild everything)
./deploy.sh dev

# Or manually rebuild Docker image
cd deploy
./build_docker.sh dev us-east-1 finatlas

# Then update ECS service
aws ecs update-service \
  --cluster finatlas-dev-cluster \
  --service finatlas-dev-backend \
  --force-new-deployment
```

## 🆘 Troubleshooting

### "Subnets can not be empty"
- **Solution**: Ensure your VPC has at least 2 subnets in different Availability Zones
- Specify subnets manually in `terraform.tfvars`:
  ```hcl
  vpc_id = "vpc-xxx"
  vpc_subnet_ids = ["subnet-xxx", "subnet-yyy"]
  ```

### "ECR repository not found"
- **Solution**: Run `terraform apply` first to create the ECR repository, then deploy

### "Docker build fails"
- **Solution**: Ensure Docker is running and you have sufficient disk space
- Check Docker logs: `docker system df`

### "ECS tasks not starting"
- **Solution**: Check CloudWatch logs, verify security groups, and ensure Ollama URL is accessible

### "API Gateway CORS errors"
- **Solution**: CORS is configured but you may need to adjust origins in API Gateway settings

## 📝 Manual Deployment Steps

If you prefer to deploy manually:

```bash
# 1. Configure Terraform variables
cd terraform/envs/dev
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars

# 2. Initialize Terraform
terraform init

# 3. Plan deployment
terraform plan

# 4. Apply infrastructure
terraform apply

# 5. Build and push Docker image
cd ../../deploy
./build_docker.sh dev us-east-1 finatlas

# 6. Update ECS service (if needed)
aws ecs update-service \
  --cluster finatlas-dev-cluster \
  --service finatlas-dev-backend \
  --force-new-deployment

# 7. Build and deploy frontend
cd ../frontend
npm run build
aws s3 sync dist/ s3://$(cd ../terraform/envs/dev && terraform output -raw s3_bucket_name) --delete

# 8. Invalidate CloudFront
CLOUDFRONT_ID=$(cd ../terraform/envs/dev && terraform output -raw cloudfront_distribution_id)
aws cloudfront create-invalidation --distribution-id $CLOUDFRONT_ID --paths "/*"
```

## 📚 Additional Resources

- [Container Deployment Guide](CONTAINER_DEPLOYMENT.md)
- [Environment Setup Guide](ENVIRONMENT_SETUP.md)
- [AWS Deployment Documentation](deploy/AWS_DEPLOYMENT.md)

## ✅ Success Checklist

After deployment, verify:

- [ ] ECS service is running (desired count = running count)
- [ ] Health check endpoint returns 200
- [ ] API Gateway is accessible
- [ ] Frontend loads correctly
- [ ] CloudWatch logs are being written
- [ ] ECR repository contains Docker image
- [ ] All Terraform resources created successfully

## 🎉 Next Steps

1. **Monitor deployment**: Check CloudWatch logs and ECS service status
2. **Test functionality**: Verify API endpoints and frontend
3. **Set up monitoring**: Configure CloudWatch alarms
4. **Optimize costs**: Review resource sizing and scaling
5. **Set up CI/CD**: Automate deployments (see `.github/workflows/deploy.yml.example`)

