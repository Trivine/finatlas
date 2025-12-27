# Deployment Guide for AWS

This directory contains scripts and configurations for deploying FinAtlas to AWS using Terraform.

## Architecture

- **Backend**: AWS Lambda with FastAPI (using Mangum adapter)
- **API Gateway**: HTTP API Gateway for Lambda
- **Frontend**: S3 + CloudFront for React application
- **Database**: DynamoDB for knowledge base storage

## Prerequisites

1. **AWS CLI** installed and configured
   ```bash
   aws configure
   ```

2. **Terraform** installed (>= 1.0)
   ```bash
   brew install terraform  # macOS
   # or download from https://terraform.io/downloads
   ```

3. **AWS Account** with appropriate permissions

## Deployment Steps

### 1. Configure Terraform Variables

Copy the example variables file:
```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
```

Edit `terraform.tfvars` with your values:
```hcl
project_name = "finatlas"
environment  = "dev"
aws_region   = "us-east-1"

ollama_base_url = "https://your-ollama-instance.com"  # Required
secret_key      = "your-secret-key-here"

tags = {
  Project   = "FinAtlas"
  ManagedBy = "Terraform"
}
```

### 2. Package Lambda Function

Build and package the Lambda function:
```bash
cd deploy
chmod +x package_lambda.sh
./package_lambda.sh
```

This creates:
- `lambda_backend.zip` - Lambda deployment package
- `lambda_layer.zip` - Lambda layer (optional)

### 3. Build Frontend

Build the React frontend:
```bash
chmod +x build_frontend.sh
export API_GATEWAY_URL="https://your-api-gateway-url.com"
./build_frontend.sh
```

### 4. Deploy with Terraform

Initialize Terraform:
```bash
cd terraform
terraform init
```

Review the plan:
```bash
terraform plan
```

Apply the configuration:
```bash
terraform apply
```

After deployment, Terraform will output:
- API Gateway URL
- CloudFront URL for frontend
- Lambda function name
- DynamoDB table name

### 5. Upload Frontend to S3

After Terraform creates the S3 bucket, upload the frontend:
```bash
cd ../frontend
aws s3 sync dist/ s3://$(terraform output -raw s3_bucket_name) --delete
```

Or use the provided script:
```bash
cd deploy
./deploy_frontend.sh
```

### 6. Update Frontend Configuration

After deployment, update the frontend to use the API Gateway URL:

1. Get the API Gateway URL:
   ```bash
   cd terraform
   terraform output api_gateway_url
   ```

2. Rebuild frontend with the API URL:
   ```bash
   cd ../deploy
   export API_GATEWAY_URL=$(cd ../terraform && terraform output -raw api_gateway_url)
   ./build_frontend.sh
   ```

3. Re-upload to S3:
   ```bash
   aws s3 sync ../frontend/dist/ s3://$(cd ../terraform && terraform output -raw s3_bucket_name) --delete
   ```

## Important Considerations

### Ollama Integration

The Lambda function needs access to Ollama. Options:

1. **Public Ollama Instance**: Use a public URL (not recommended for production)
2. **VPC with EC2**: Run Ollama on EC2 in a VPC, Lambda connects via VPC
3. **ECS/Fargate**: Run Ollama in ECS/Fargate container
4. **Alternative LLM**: Use AWS Bedrock or other cloud LLM services

For VPC configuration, update `terraform/modules/lambda-backend/main.tf`:
```hcl
vpc_config {
  subnet_ids         = ["subnet-xxx", "subnet-yyy"]
  security_group_ids = [aws_security_group.lambda_sg.id]
}
```

### ChromaDB Storage

ChromaDB requires persistent storage. Options:

1. **DynamoDB**: Use DynamoDB as vector store (recommended for Lambda)
2. **EFS**: Mount EFS to Lambda for file-based storage
3. **S3**: Use S3 with local caching in `/tmp`

Update the knowledge base service to use DynamoDB in Lambda environment.

### Environment Variables

For production, use AWS Secrets Manager:

```hcl
resource "aws_secretsmanager_secret" "app_secrets" {
  name = "${var.project_name}-${var.environment}-secrets"
}

# Reference in Lambda
environment {
  variables = {
    SECRET_KEY_ARN = aws_secretsmanager_secret.app_secrets.arn
  }
}
```

### Cold Starts

Lambda cold starts can be slow. Consider:

1. Provisioned concurrency
2. Optimizing package size
3. Using Lambda layers for dependencies
4. Keeping functions warm with CloudWatch Events

## Monitoring

CloudWatch Logs are automatically configured for:
- Lambda function logs: `/aws/lambda/finatlas-dev-backend`
- API Gateway logs: `/aws/apigateway/finatlas-dev-api`

View logs:
```bash
aws logs tail /aws/lambda/finatlas-dev-backend --follow
```

## Cleanup

To destroy all resources:
```bash
cd terraform
terraform destroy
```

## Troubleshooting

### Lambda Timeout

Increase timeout in `terraform.tfvars`:
```hcl
lambda_timeout = 900  # 15 minutes max
```

### Memory Issues

Increase Lambda memory:
```hcl
lambda_memory = 1024  # or higher
```

### API Gateway CORS Issues

CORS is configured in the API Gateway module. Verify headers in browser console.

### Frontend Not Updating

CloudFront caching can delay updates. Invalidate cache:
```bash
aws cloudfront create-invalidation \
  --distribution-id $(cd terraform && terraform output -raw cloudfront_distribution_id) \
  --paths "/*"
```

## Cost Optimization

1. Use DynamoDB On-Demand billing (PAY_PER_REQUEST)
2. Enable CloudFront caching
3. Use S3 lifecycle policies for old versions
4. Monitor Lambda invocations and optimize

## Security Best Practices

1. Use AWS Secrets Manager for sensitive data
2. Enable VPC for Lambda if accessing private resources
3. Use IAM roles with least privilege
4. Enable CloudFront SSL/TLS
5. Use WAF for API Gateway (optional)
6. Enable CloudWatch alarms for errors
7. Regular security audits

## Support

For issues or questions, refer to:
- Terraform documentation: https://terraform.io/docs
- AWS Lambda documentation: https://docs.aws.amazon.com/lambda
- AWS API Gateway documentation: https://docs.aws.amazon.com/apigateway

