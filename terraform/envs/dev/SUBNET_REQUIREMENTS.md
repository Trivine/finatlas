# Subnet Requirements for Deployment

## ⚠️ Important: Subnet Configuration

The AWS deployment **requires at least 2 subnets in different Availability Zones** for:
- Application Load Balancer (ALB)
- ECS Fargate Service
- API Gateway VPC Link

## Problem: Default VPC May Not Have Enough Subnets

If you're getting errors like:
- "At least two subnets in two different Availability Zones must be specified"
- "SubnetIds for a vpc link cannot be empty"
- "subnets can not be empty"

This means your default VPC either:
1. Doesn't have subnets
2. Has subnets but not in different AZs
3. The subnet query isn't returning results

## Solutions

### Option 1: Use Your Own VPC (Recommended)

Edit `terraform.tfvars`:

```hcl
vpc_id = "vpc-xxxxxxxxx"
vpc_subnet_ids = [
  "subnet-xxxxxxxxx",  # In AZ us-east-1a
  "subnet-yyyyyyyyy"   # In AZ us-east-1b
]
```

**How to find your VPC and subnets:**
```bash
# List VPCs
aws ec2 describe-vpcs --query 'Vpcs[*].[VpcId,CidrBlock,IsDefault]' --output table

# List subnets in a VPC (replace vpc-xxx with your VPC ID)
aws ec2 describe-subnets --filters "Name=vpc-id,Values=vpc-xxx" --query 'Subnets[*].[SubnetId,AvailabilityZone,CidrBlock]' --output table
```

### Option 2: Create Subnets in Default VPC

If you want to use the default VPC, ensure it has at least 2 subnets in different AZs:

```bash
# Check current subnets in default VPC
aws ec2 describe-vpcs --filters "Name=isDefault,Values=true" --query 'Vpcs[0].VpcId' --output text | xargs -I {} aws ec2 describe-subnets --filters "Name=vpc-id,Values={}" --query 'Subnets[*].[SubnetId,AvailabilityZone]' --output table

# If you need to create more subnets:
# 1. Get default VPC ID
VPC_ID=$(aws ec2 describe-vpcs --filters "Name=isDefault,Values=true" --query 'Vpcs[0].VpcId' --output text)

# 2. Get available AZs
aws ec2 describe-availability-zones --query 'AvailabilityZones[*].ZoneName' --output text

# 3. Create subnet in a different AZ (example)
# aws ec2 create-subnet --vpc-id $VPC_ID --cidr-block 172.31.96.0/20 --availability-zone us-east-1b
```

### Option 3: Manual Subnet Specification

Even if using default VPC, you can manually specify subnet IDs:

1. Get subnet IDs:
```bash
aws ec2 describe-subnets --filters "Name=default-for-az,Values=true" --query 'Subnets[*].[SubnetId,AvailabilityZone]' --output table
```

2. Edit `terraform.tfvars`:
```hcl
# Leave vpc_id empty for default VPC
vpc_id = ""

# But specify subnet IDs manually
vpc_subnet_ids = [
  "subnet-xxxxxxxxx",  # Must be in different AZ
  "subnet-yyyyyyyyy"   # Must be in different AZ
]
```

## Verification

After updating `terraform.tfvars`, verify the configuration:

```bash
cd terraform/envs/dev
terraform validate
terraform plan
```

The plan should show subnet IDs being used for:
- ALB
- ECS Service
- VPC Link

## Common Issues

### Issue: "No subnets found"
- **Cause**: Default VPC query isn't working
- **Solution**: Manually specify subnet IDs in `terraform.tfvars`

### Issue: "Only 1 subnet found"
- **Cause**: Default VPC only has 1 subnet
- **Solution**: Create another subnet in a different AZ, or use a different VPC

### Issue: "Subnets in same AZ"
- **Cause**: Multiple subnets but all in same Availability Zone
- **Solution**: Use subnets from different AZs (check with `aws ec2 describe-subnets`)

## Quick Fix Script

If you have AWS CLI configured, you can quickly find and set subnet IDs:

```bash
cd terraform/envs/dev

# Get first 2 subnets from default VPC
SUBNETS=$(aws ec2 describe-vpcs --filters "Name=isDefault,Values=true" --query 'Vpcs[0].VpcId' --output text | xargs -I {} aws ec2 describe-subnets --filters "Name=vpc-id,Values={}" --query 'Subnets[0:2].SubnetId' --output text)

# Check if we got 2 subnets
if [ $(echo $SUBNETS | wc -w) -ge 2 ]; then
    echo "Found subnets: $SUBNETS"
    # Add to terraform.tfvars:
    # vpc_subnet_ids = [$(echo $SUBNETS | sed 's/ /", "/g' | sed 's/^/"/' | sed 's/$/"/')]
else
    echo "Need at least 2 subnets. Current VPC may not be suitable."
fi
```

