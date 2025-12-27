# AWS Deployment - Quick Reference

## 🚀 Fastest Way to Deploy

```bash
cd deploy
./deploy.sh
```

This automated script handles everything!

## 📋 Prerequisites

1. AWS CLI configured: `aws configure`
2. Terraform installed
3. Python 3.9+ installed
4. Node.js 18+ installed

## ⚙️ Configuration

### 1. Edit Terraform Variables

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars with your values
```

**Required Settings**:
- `ollama_base_url` - URL to Ollama service (or use VPC)
- `secret_key` - Secure secret key
- `aws_region` - Your preferred AWS region

### 2. Ollama Setup Options

**Option A: Public URL** (Quick start, not for production)
```hcl
ollama_base_url = "https://your-ollama-instance.com"
```

**Option B: EC2 + VPC** (More secure)
1. Launch EC2 instance with Ollama
2. Configure in `terraform.tfvars`:
```hcl
vpc_id = "vpc-xxx"
vpc_subnet_ids = ["subnet-xxx", "subnet-yyy"]
ollama_base_url = "http://ec2-private-ip:11434"
```

**Option C: Cloud LLM** (Recommended for production)
- Use AWS Bedrock, OpenAI, or Anthropic
- Update code to use cloud LLM SDK

## 📦 Manual Deployment Steps

### Step 1: Package Lambda
```bash
cd deploy
./package_lambda.sh
```

### Step 2: Deploy Infrastructure
```bash
cd terraform
terraform init
terraform plan
terraform apply
```

### Step 3: Deploy Frontend
```bash
# Build with API URL
cd frontend
API_URL=$(cd ../terraform && terraform output -raw api_gateway_url)
echo "VITE_API_URL=$API_URL" > .env.production
npm run build

# Deploy to S3
S3_BUCKET=$(cd ../terraform && terraform output -raw s3_bucket_name)
aws s3 sync dist/ "s3://$S3_BUCKET" --delete

# Invalidate CloudFront
CLOUDFRONT_ID=$(cd ../terraform && terraform output -raw cloudfront_distribution_id)
aws cloudfront create-invalidation --distribution-id "$CLOUDFRONT_ID" --paths "/*"
```

## 🧪 Testing

```bash
# Get URLs
API_URL=$(cd terraform && terraform output -raw api_gateway_url)
FRONTEND_URL=$(cd terraform && terraform output -raw frontend_url)

# Test API
curl $API_URL/health

# Open frontend
open $FRONTEND_URL  # or echo the URL
```

## 📊 Monitor Logs

```bash
# Lambda logs
aws logs tail /aws/lambda/finatlas-prod-backend --follow

# API Gateway logs
aws logs tail /aws/apigateway/finatlas-prod-api --follow
```

## 🗑️ Cleanup

```bash
cd terraform
terraform destroy
```

## 📚 Full Documentation

- **Detailed Guide**: `deploy/AWS_DEPLOYMENT.md`
- **Quick Start**: `DEPLOYMENT_QUICKSTART.md`
- **Terraform**: `terraform/README.md`

## ⚠️ Common Issues

**Lambda timeout**: Increase `lambda_timeout` in terraform.tfvars

**Frontend not loading**: Check S3 permissions and CloudFront status

**API errors**: Check CloudWatch logs

**Ollama connection**: Verify URL and network configuration

