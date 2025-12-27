# Container-Based Deployment Guide

FinAtlas is now deployed using **Docker containers on AWS ECS Fargate** instead of AWS Lambda.

## 🐳 Architecture

The application is deployed as:
- **Backend**: Docker container running on ECS Fargate
- **Load Balancer**: Application Load Balancer (ALB)
- **API Gateway**: HTTP API Gateway (optional, can use ALB directly)
- **Container Registry**: Amazon ECR for Docker images
- **Frontend**: S3 + CloudFront (unchanged)

## 📁 New Structure

```
terraform/
├── modules/
│   ├── ecs-backend/      # ECS Fargate service module
│   ├── alb/              # Application Load Balancer module
│   ├── api-gateway/      # API Gateway (integrated with ALB)
│   ├── dynamodb/
│   └── frontend/
├── envs/
│   ├── dev/              # Development environment
│   └── prod/             # Production environment
```

## 🚀 Quick Deployment

### Development
```bash
cd deploy
./deploy-env.sh dev
```

### Production
```bash
cd deploy
./deploy-env.sh prod
```

## 📋 Prerequisites

1. **Docker** - Installed and running
2. **AWS CLI** - Configured with credentials
3. **Terraform** - Installed
4. **ECR Repository** - Created by Terraform

## 🔧 Configuration

### Development (`terraform/envs/dev/terraform.tfvars`)

```hcl
project_name = "finatlas"
environment  = "dev"
aws_region   = "us-east-1"

# ECS Configuration
cpu           = 512    # CPU units
memory        = 1024   # Memory in MB
desired_count = 1      # Number of tasks

# Ollama Configuration
ollama_base_url = "http://your-ollama-instance:11434"

# VPC (optional - uses default VPC if not specified)
# vpc_id = ""
# vpc_subnet_ids = []
assign_public_ip = true
```

### Production (`terraform/envs/prod/terraform.tfvars`)

```hcl
project_name = "finatlas"
environment  = "prod"
aws_region   = "us-east-1"

# ECS Configuration
cpu           = 1024   # Higher CPU
memory        = 2048   # Higher memory
desired_count = 2      # Multiple tasks for HA

# VPC (required)
vpc_id = "vpc-xxx"
vpc_subnet_ids = ["subnet-xxx", "subnet-yyy"]
assign_public_ip = false  # Use NAT gateway

# SSL Certificate (recommended)
# certificate_arn = "arn:aws:acm:..."
```

## 🔨 Building Docker Image

The Docker image is automatically built and pushed during deployment:

```bash
cd deploy
./build_docker.sh dev us-east-1 finatlas
```

Or manually:

```bash
# Login to ECR
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin <ECR_URI>

# Build image
cd backend
docker build -t finatlas-dev-backend:latest .

# Tag and push
docker tag finatlas-dev-backend:latest <ECR_URI>:latest
docker push <ECR_URI>:latest
```

## 📊 Deployment Process

The `deploy-env.sh` script automates:

1. ✅ Terraform initialization
2. ✅ Infrastructure deployment (ECS, ALB, API Gateway, etc.)
3. ✅ Docker image build and push to ECR
4. ✅ ECS service update with new image
5. ✅ Frontend build and deployment
6. ✅ CloudFront cache invalidation

## 🔑 Key Differences from Lambda

| Feature | Lambda | ECS Fargate |
|---------|--------|-------------|
| **Runtime** | Managed | Docker container |
| **Cold Start** | Yes | Minimal (container keeps running) |
| **Memory** | Up to 10GB | Configurable (512MB - 30GB) |
| **Timeout** | 15 minutes max | No limit |
| **Scaling** | Automatic | Auto-scaling configurable |
| **State** | Stateless | Can maintain state |
| **Dependencies** | Lambda layer/ZIP | Docker image |

## 📝 Dockerfile

The Dockerfile is located at `backend/Dockerfile`:

```dockerfile
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 🔄 Updating the Application

To update the application after code changes:

```bash
# 1. Make code changes
# 2. Deploy again (script handles image rebuild)
./deploy/deploy-env.sh dev

# Or manually rebuild and push image
./deploy/build_docker.sh dev us-east-1 finatlas

# Then update ECS service
aws ecs update-service \
  --cluster finatlas-dev-cluster \
  --service finatlas-dev-backend \
  --force-new-deployment
```

## 📈 Monitoring

- **ECS Service**: Check task status in AWS Console
- **CloudWatch Logs**: `/ecs/finatlas-{env}-backend`
- **ALB Access Logs**: S3 bucket `finatlas-{env}-alb-logs`
- **API Gateway Logs**: `/aws/apigateway/...`

## 🆘 Troubleshooting

### Image pull errors
- Check ECR repository exists
- Verify IAM permissions for ECS execution role
- Ensure image is pushed to correct repository

### Tasks not starting
- Check CloudWatch logs
- Verify security groups allow traffic
- Check VPC/subnet configuration
- Ensure Ollama URL is accessible from ECS tasks

### Health check failures
- Verify `/health` endpoint returns 200
- Check security groups allow ALB → ECS traffic
- Review task logs in CloudWatch

## 💰 Cost Considerations

ECS Fargate pricing:
- **CPU**: ~$0.04048 per vCPU per hour
- **Memory**: ~$0.004445 per GB per hour
- **Example**: 1 vCPU + 2GB = ~$0.05/hour = ~$36/month (if running 24/7)

Compare to Lambda:
- Pay per request (1M requests = ~$0.20)
- Better for low/irregular traffic
- ECS better for consistent/high traffic

## ✅ Benefits of Container Deployment

1. ✅ **No cold starts** - Containers stay warm
2. ✅ **Long-running processes** - No 15-minute timeout
3. ✅ **Better resource control** - Exact CPU/memory allocation
4. ✅ **Local development** - Run same container locally
5. ✅ **Flexibility** - Easier to add dependencies
6. ✅ **Scalability** - Horizontal scaling with ECS

## 📚 Additional Resources

- [ECS Documentation](https://docs.aws.amazon.com/ecs/)
- [Fargate Documentation](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html)
- [ECR Documentation](https://docs.aws.amazon.com/ecr/)

