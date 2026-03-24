# AWS Lambda Deployment Script
# Deploy Text Agent to AWS Lambda

#!/usr/bin/env bash

set -e

FUNCTION_NAME="text-agent"
REGION="us-east-1"
RUNTIME="python3.11"
HANDLER="lambda_function.lambda_handler"
ROLE_ARN="${LAMBDA_EXECUTION_ROLE}"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo "======================================"
echo "🚀 Lambda Deployment"
echo "======================================"
echo ""

# Check prerequisites
echo "Checking prerequisites..."

if ! command -v aws &> /dev/null; then
    echo -e "${RED}AWS CLI not installed. Install from: https://aws.amazon.com/cli/${NC}"
    exit 1
fi

if ! command -v zip &> /dev/null; then
    echo -e "${RED}zip not found. Please install zip.${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Prerequisites met${NC}"
echo ""

# Create deployment package
echo "Creating deployment package..."
rm -rf package lambda-deployment.zip
mkdir package

# Install dependencies
pip install -r requirements-lambda.txt -t ./package --platform manylinux2014_x86_64 --only-binary=:all:

# Copy Lambda function
cp lambda_function.py ./package/

# Create zip
cd package
zip -r ../lambda-deployment.zip .
cd ..

echo -e "${GREEN}✓ Deployment package created: lambda-deployment.zip${NC}"
echo ""

# Check if function exists
if aws lambda get-function --function-name $FUNCTION_NAME --region $REGION 2>/dev/null; then
    echo "Function exists. Updating code..."
    aws lambda update-function-code \
        --function-name $FUNCTION_NAME \
        --zip-file fileb://lambda-deployment.zip \
        --region $REGION
    echo -e "${GREEN}✓ Function updated${NC}"
else
    echo "Creating new function..."
    
    if [ -z "$ROLE_ARN" ]; then
        echo -e "${RED}LAMBDA_EXECUTION_ROLE environment variable not set${NC}"
        echo "Create a role with Lambda execution permissions and set:"
        echo "  export LAMBDA_EXECUTION_ROLE=arn:aws:iam::YOUR_ACCOUNT:role/lambda-execution-role"
        exit 1
    fi
    
    aws lambda create-function \
        --function-name $FUNCTION_NAME \
        --runtime $RUNTIME \
        --handler $HANDLER \
        --role $ROLE_ARN \
        --zip-file fileb://lambda-deployment.zip \
        --region $REGION \
        --timeout 30 \
        --memory-size 128
    
    echo -e "${GREEN}✓ Function created${NC}"
fi

echo ""
echo "======================================"
echo "Testing function..."
echo "======================================"

# Test the function
aws lambda invoke \
    --function-name $FUNCTION_NAME \
    --region $REGION \
    --payload '{"command": "what time is it"}' \
    response.json

echo "Response:"
cat response.json
echo ""

# Cleanup
rm -f response.json

echo ""
echo "======================================"
echo "✅ Deployment Complete!"
echo "======================================"
echo ""
echo "Test with AWS CLI:"
echo "  aws lambda invoke --function-name $FUNCTION_NAME --payload '{\"command\":\"hello\"}' response.json"
echo ""
echo "Or configure API Gateway to expose as REST endpoint."
echo ""
