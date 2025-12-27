# Quick Start: Deploy FinAtlas to AWS

## 🚀 Fastest Deployment Path

### Prerequisites Check

```bash
# Check AWS CLI
aws --version

# Check Terraform
terraform version

# Check Python
python3 --version

# Check Node.js
node --version
```

### 1. Configure AWS (if not done)

```bash
aws configure
# Enter your AWS credentials
# Default region: us-east-1 (or your preferred region)
```

### 2. Run Automated Deployment

```bash
cd deploy
./deploy.sh
```

**That's it!** The script handles everything.

## 📝 Manual Deployment (5 Steps)

### Step 1: Configure Terraform

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars

# Edit terraform.tfvars with your values
nano terraform.tfvars  # or use your preferred editor
```

**Required changes**:
- Set `ollama_base_url` (or use VPC for private Ollama)
- Set `secret_key` to a secure value
- Adjust `aws_region` if needed

### Step 2: Package Lambda

```bash
cd ../deploy
./package_lambda.sh
```

### Step 3: Deploy Infrastructure

```bash
cd ../terraform
terraform init
terraform plan
terraform apply  # Type 'yes' when prompted
```

### Step 4: Deploy Frontend

```bash
# Get API URL
API_URL=$(terraform output -raw api_gateway_url)

# Build frontend with API URL
cd ../frontend
echo "VITE_API_URL=$API_URL" > .env.production
npm run build

# Deploy to S3
S3_BUCKET=$(cd ../terraform && terraform output -raw s3_bucket_name)
aws s3 sync dist/ "s3://$S3_BUCKET" --delete

# Invalidate CloudFront
CLOUDFRONT_ID=$(cd ../terraform && terraform output -raw cloudfront_distribution_id)
aws cloudfront create-invalidation --distribution-id "$CLOUDFRONT_ID" --paths "/*"
```

### Step 5: Test

```bash
# Get URLs
API_URL=$(cd terraform && terraform output -raw api_gateway_url)
FRONTEND_URL=$(cd terraform && terraform output -raw frontend_url)

# Test API
curl $API_URL/health

# Open frontend
echo "Frontend: $FRONTEND_URL"
```

## ⚠️ Important Notes

### Ollama Configuration

You need Ollama accessible from Lambda. Options:

1. **Public URL** (easiest, not recommended for production):
   ```hcl
   ollama_base_url = "https://your-ollama-instance.com"
   ```

2. **VPC with EC2** (more secure):
   - Launch EC2 with Ollama
   - Configure VPC in `terraform.tfvars`:
     ```hcl
     vpc_id = "vpc-xxx"
     vpc_subnet_ids = ["subnet-xxx", "subnet-yyy"]
     ollama_base_url = "http://ec2-private-ip:11434"
     ```

3. **Cloud LLM** (recommended):
   - Use AWS Bedrock, OpenAI, or Anthropic
   - Update code to use cloud LLM SDK
   - No Ollama needed

### Troubleshooting

**Lambda timeout?**
- Increase `lambda_timeout` in terraform.tfvars
- Check Ollama response time

**Frontend not loading?**
- Check S3 bucket permissions
- Verify CloudFront distribution status
- Check browser console for errors

**API errors?**
- Check CloudWatch logs: `aws logs tail /aws/lambda/finatlas-prod-backend --follow`
- Verify Lambda function deployed successfully
- Check API Gateway logs

## 📚 Full Documentation

See `deploy/AWS_DEPLOYMENT.md` for detailed documentation.

## 🆘 Need Help?

1. Check CloudWatch logs
2. Review `deploy/AWS_DEPLOYMENT.md`
3. Check Terraform output
4. Verify AWS credentials

## 🎉 Success!

Once deployed, you'll have:
- ✅ Lambda function with FastAPI backend
- ✅ API Gateway with HTTP API
- ✅ DynamoDB for knowledge base
- ✅ S3 + CloudFront for frontend
- ✅ Full monitoring and logging

Access your app at the CloudFront URL!

