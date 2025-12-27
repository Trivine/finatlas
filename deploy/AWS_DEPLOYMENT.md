# AWS Deployment Guide for FinAtlas

Complete guide to deploy FinAtlas to AWS using Terraform.

## Prerequisites

1. **AWS Account** with appropriate permissions
2. **AWS CLI** installed and configured (`aws configure`)
3. **Terraform** >= 1.0 installed
4. **Python 3.9+** installed
5. **Node.js 18+** installed
6. **Ollama** accessible from Lambda (or use cloud LLM)

## Quick Start

### Option 1: Automated Deployment (Recommended)

```bash
cd deploy
chmod +x deploy.sh
./deploy.sh
```

This script will:
1. ✅ Check prerequisites
2. ✅ Package Lambda function
3. ✅ Build frontend
4. ✅ Initialize Terraform
5. ✅ Deploy infrastructure
6. ✅ Deploy frontend to S3
7. ✅ Invalidate CloudFront cache

### Option 2: Manual Deployment

Follow the steps below for manual deployment.

## Step-by-Step Deployment

### 1. Configure AWS Credentials

```bash
aws configure
# Enter your AWS Access Key ID
# Enter your AWS Secret Access Key
# Enter default region (e.g., us-east-1)
# Enter output format (json)
```

Verify credentials:
```bash
aws sts get-caller-identity
```

### 2. Configure Terraform Variables

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
```

Edit `terraform.tfvars`:

```hcl
project_name = "finatlas"
environment  = "prod"
aws_region   = "us-east-1"

lambda_timeout = 900  # 15 minutes max
lambda_memory  = 1024  # Increase if needed

# IMPORTANT: Configure Ollama URL
# Option 1: Public Ollama instance
ollama_base_url = "https://your-ollama-instance.com"

# Option 2: EC2 instance in VPC (configure VPC in Lambda)
# ollama_base_url = "http://internal-ip:11434"
# vpc_subnet_ids = ["subnet-xxx", "subnet-yyy"]
# vpc_id = "vpc-xxx"

ollama_model    = "llama3.2"
chroma_db_path  = "/tmp/chroma_db"  # Lambda /tmp directory
secret_key      = "your-secure-secret-key-here"  # Use AWS Secrets Manager in production

tags = {
  Project   = "FinAtlas"
  ManagedBy = "Terraform"
  Environment = "prod"
}
```

### 3. Package Lambda Function

```bash
cd deploy
chmod +x package_lambda.sh
./package_lambda.sh
```

This creates:
- `lambda_backend.zip` - Lambda deployment package
- `lambda_layer.zip` - Optional Lambda layer

**Note**: The package includes all dependencies. For large packages (>50MB), consider:
- Using Lambda layers
- Excluding unnecessary dependencies
- Using container images instead

### 4. Initialize Terraform

```bash
cd terraform
terraform init
```

### 5. Review Terraform Plan

```bash
terraform plan
```

Review the plan to see what resources will be created:
- Lambda function
- API Gateway
- DynamoDB table
- S3 bucket
- CloudFront distribution
- IAM roles and policies

### 6. Deploy Infrastructure

```bash
terraform apply
```

Type `yes` when prompted. This will create all AWS resources.

### 7. Get Deployment Outputs

```bash
terraform output
```

Save the important outputs:
- `api_gateway_url` - API endpoint
- `frontend_url` - CloudFront URL
- `s3_bucket_name` - S3 bucket name

### 8. Build Frontend with API URL

```bash
cd ../frontend

# Create .env.production with API URL
echo "VITE_API_URL=$(cd ../terraform && terraform output -raw api_gateway_url)" > .env.production

# Build
npm run build
```

### 9. Deploy Frontend to S3

```bash
S3_BUCKET=$(cd ../terraform && terraform output -raw s3_bucket_name)
aws s3 sync dist/ "s3://$S3_BUCKET" --delete
```

### 10. Invalidate CloudFront Cache

```bash
CLOUDFRONT_ID=$(cd terraform && terraform output -raw cloudfront_distribution_id)
aws cloudfront create-invalidation \
    --distribution-id "$CLOUDFRONT_ID" \
    --paths "/*"
```

## Post-Deployment

### Test the Deployment

1. **Test API Health**:
   ```bash
   API_URL=$(cd terraform && terraform output -raw api_gateway_url)
   curl $API_URL/health
   ```

2. **Test API Endpoints**:
   ```bash
   curl $API_URL/api/knowledge-base/documents
   ```

3. **Open Frontend**:
   ```bash
   FRONTEND_URL=$(cd terraform && terraform output -raw frontend_url)
   echo "Open: $FRONTEND_URL"
   ```

### Monitor Logs

```bash
# Lambda logs
aws logs tail /aws/lambda/finatlas-prod-backend --follow

# API Gateway logs
aws logs tail /aws/apigateway/finatlas-prod-api --follow
```

### Check Performance

1. Open Analytics dashboard in frontend
2. Check `/api/performance/stats` endpoint
3. Monitor CloudWatch metrics

## Important Configuration Notes

### Ollama Configuration

For Lambda to access Ollama, you have several options:

#### Option 1: Public Ollama Instance
- Set `ollama_base_url` to public URL
- Ensure security (use authentication if possible)

#### Option 2: EC2 + VPC
1. Launch EC2 instance with Ollama
2. Configure Lambda VPC settings:
   ```hcl
   vpc_subnet_ids = ["subnet-xxx", "subnet-yyy"]
   vpc_id = "vpc-xxx"
   ```
3. Set `ollama_base_url` to EC2 private IP

#### Option 3: ECS/Fargate
- Run Ollama in ECS/Fargate container
- Use service discovery or ALB
- Configure Lambda VPC if needed

#### Option 4: Cloud LLM (Recommended for Production)
- Use AWS Bedrock
- Use OpenAI/Anthropic APIs
- Update code to use cloud LLM SDK

### ChromaDB Storage

ChromaDB needs persistent storage. Options:

1. **S3 Backend** (Recommended):
   - Store ChromaDB data in S3
   - Mount S3 as filesystem in Lambda
   - Or use S3 for backup, local /tmp for cache

2. **EFS** (For large datasets):
   - Mount EFS to Lambda
   - Persistent, shared storage
   - Higher cost but better performance

3. **DynamoDB** (Future):
   - Migrate to DynamoDB as vector store
   - Better for serverless architecture

### Environment Variables

For production, use AWS Secrets Manager:

1. Create secret:
   ```bash
   aws secretsmanager create-secret \
     --name finatlas-prod-secrets \
     --secret-string '{"secret_key":"your-key","ollama_url":"https://..."}'
   ```

2. Update Lambda to read from Secrets Manager
3. Grant Lambda IAM permission to read secret

### Lambda Configuration

- **Memory**: Start with 512MB, increase if needed
- **Timeout**: 15 minutes max (900 seconds)
- **Concurrency**: Set reserved concurrency if needed
- **VPC**: Only if accessing private resources (adds cold start penalty)

## Troubleshooting

### Lambda Timeout

**Symptoms**: Request times out
**Solutions**:
- Increase Lambda timeout
- Optimize code (use caching)
- Check Ollama response time
- Use faster LLM model

### Lambda Memory Issues

**Symptoms**: Out of memory errors
**Solutions**:
- Increase Lambda memory
- Reduce package size
- Use Lambda layers
- Optimize dependencies

### API Gateway 502 Errors

**Symptoms**: 502 Bad Gateway
**Solutions**:
- Check Lambda logs
- Verify Lambda function is deployed
- Check Lambda permissions
- Verify API Gateway integration

### Frontend Not Loading

**Symptoms**: Blank page or errors
**Solutions**:
- Check S3 bucket policy
- Verify CloudFront distribution
- Check browser console for errors
- Verify API URL is correct
- Check CORS configuration

### Slow Performance

**Symptoms**: Slow responses
**Solutions**:
- Enable caching (already implemented)
- Check CloudWatch metrics
- Optimize Lambda code
- Use provisioned concurrency
- Consider Regional API Gateway

### ChromaDB Errors

**Symptoms**: Database errors in logs
**Solutions**:
- Check /tmp directory permissions
- Verify storage path is correct
- Ensure sufficient /tmp space (512MB max)
- Consider using S3 or EFS backend

## Cost Optimization

1. **DynamoDB**: Use PAY_PER_REQUEST billing mode
2. **CloudFront**: Enable caching to reduce origin requests
3. **Lambda**: Optimize package size, use layers
4. **S3**: Enable lifecycle policies for old versions
5. **Logs**: Set log retention limits
6. **API Gateway**: Use caching where possible

## Security Best Practices

1. ✅ Use AWS Secrets Manager for sensitive data
2. ✅ Enable VPC for Lambda if accessing private resources
3. ✅ Use IAM roles with least privilege
4. ✅ Enable CloudFront SSL/TLS
5. ✅ Enable API Gateway throttling
6. ✅ Enable CloudWatch alarms
7. ✅ Regular security audits
8. ✅ Enable WAF for API Gateway (optional)

## Cleanup

To destroy all resources:

```bash
cd terraform
terraform destroy
```

**Warning**: This will delete all resources including data!

## Support

For issues:
1. Check CloudWatch logs
2. Review Terraform state
3. Check AWS service health
4. Review this documentation
5. Check GitHub issues

## Next Steps

1. Set up CI/CD pipeline
2. Configure monitoring and alerting
3. Set up backup strategy
4. Configure auto-scaling
5. Set up staging environment
6. Implement blue-green deployments

