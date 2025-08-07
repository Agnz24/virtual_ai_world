#!/usr/bin/env python3
"""
Cloud deployment script for Virtual AI World
Supports AWS, GCP, and Azure deployment
"""

import argparse
import subprocess
import sys
import os
from pathlib import Path

def create_dockerfile():
    """Create Dockerfile for containerized deployment"""
    dockerfile_content = """
FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    curl \\
    && rm -rf /var/lib/apt/lists/*

# Install Ollama (optional for cloud deployment)
RUN curl -fsSL https://ollama.ai/install.sh | sh

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p memories temp_files vector_db

# Expose port
EXPOSE 8501

# Set environment variables
ENV PYTHONPATH=/app
ENV STREAMLIT_SERVER_PORT=8501
ENV STREAMLIT_SERVER_ADDRESS=0.0.0.0

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \\
    CMD curl -f http://localhost:8501/_stcore/health || exit 1

# Start command
CMD ["python", "main.py", "web"]
"""
    
    with open("Dockerfile", "w") as f:
        f.write(dockerfile_content)
    
    print("✅ Created Dockerfile")

def create_docker_compose():
    """Create docker-compose.yml for local development"""
    compose_content = """
version: '3.8'

services:
  virtual-ai-world:
    build: .
    ports:
      - "8501:8501"
    volumes:
      - ./memories:/app/memories
      - ./vector_db:/app/vector_db
      - ./temp_files:/app/temp_files
    environment:
      - PYTHONPATH=/app
      - LOCAL_ONLY=true
    restart: unless-stopped
    
  # Optional: Add a database for production
  # postgres:
  #   image: postgres:13
  #   environment:
  #     POSTGRES_DB: virtual_ai_world
  #     POSTGRES_USER: ai_user
  #     POSTGRES_PASSWORD: secure_password
  #   volumes:
  #     - postgres_data:/var/lib/postgresql/data
  #   ports:
  #     - "5432:5432"

# volumes:
#   postgres_data:
"""
    
    with open("docker-compose.yml", "w") as f:
        f.write(compose_content)
    
    print("✅ Created docker-compose.yml")

def deploy_to_cloud(platform, instance_type="small"):
    """Deploy to specified cloud platform"""
    
    if platform == "aws":
        deploy_to_aws(instance_type)
    elif platform == "gcp":
        deploy_to_gcp(instance_type)
    elif platform == "azure":
        deploy_to_azure(instance_type)
    else:
        print(f"❌ Unsupported platform: {platform}")
        sys.exit(1)

def deploy_to_aws(instance_type):
    """Deploy to AWS using ECS/Fargate"""
    print("🚀 Deploying to AWS...")
    
    # Create task definition
    task_definition = {
        "family": "virtual-ai-world",
        "networkMode": "awsvpc",
        "requiresCompatibilities": ["FARGATE"],
        "cpu": "1024" if instance_type == "small" else "2048",
        "memory": "2048" if instance_type == "small" else "4096",
        "containerDefinitions": [
            {
                "name": "virtual-ai-world",
                "image": "your-account.dkr.ecr.region.amazonaws.com/virtual-ai-world:latest",
                "portMappings": [{"containerPort": 8501}],
                "environment": [
                    {"name": "LOCAL_ONLY", "value": "false"},
                    {"name": "CLOUD_PROVIDER", "value": "aws"}
                ]
            }
        ]
    }
    
    print("📋 Task definition created")
    print("🔧 Next steps:")
    print("1. Build and push Docker image to ECR")
    print("2. Create ECS cluster")
    print("3. Create service with task definition")
    print("4. Configure load balancer")

def deploy_to_gcp(instance_type):
    """Deploy to Google Cloud using Cloud Run"""
    print("🚀 Deploying to Google Cloud...")
    
    # Cloud Run deployment command
    deploy_cmd = f"""
gcloud run deploy virtual-ai-world \\
    --image gcr.io/PROJECT_ID/virtual-ai-world \\
    --platform managed \\
    --region us-central1 \\
    --allow-unauthenticated \\
    --memory {"2Gi" if instance_type == "small" else "4Gi"} \\
    --cpu {"1" if instance_type == "small" else "2"} \\
    --port 8501
"""
    
    print("📋 Cloud Run deployment command:")
    print(deploy_cmd)

def deploy_to_azure(instance_type):
    """Deploy to Azure using Container Instances"""
    print("🚀 Deploying to Azure...")
    
    # Azure Container Instances deployment
    deploy_cmd = f"""
az container create \\
    --resource-group virtual-ai-world-rg \\
    --name virtual-ai-world \\
    --image your-registry.azurecr.io/virtual-ai-world:latest \\
    --cpu {"1" if instance_type == "small" else "2"} \\
    --memory {"2" if instance_type == "small" else "4"} \\
    --ports 8501 \\
    --dns-name-label virtual-ai-world-unique
"""
    
    print("📋 Azure deployment command:")
    print(deploy_cmd)

def main():
    parser = argparse.ArgumentParser(description="Deploy Virtual AI World to cloud")
    parser.add_argument("--platform", choices=["aws", "gcp", "azure", "docker"], 
                       default="docker", help="Deployment platform")
    parser.add_argument("--instance-type", choices=["small", "medium", "large"],
                       default="small", help="Instance size")
    parser.add_argument("--prepare-only", action="store_true",
                       help="Only create deployment files, don't deploy")
    
    args = parser.parse_args()
    
    print("🤖 Virtual AI World - Cloud Deployment")
    print("=" * 40)
    
    # Create deployment files
    create_dockerfile()
    create_docker_compose()
    
    if args.prepare_only:
        print("✅ Deployment files created. Use docker-compose up to test locally.")
        return
    
    if args.platform == "docker":
        print("🐳 Building and running with Docker...")
        subprocess.run(["docker-compose", "up", "--build", "-d"])
        print("✅ Virtual AI World is running at http://localhost:8501")
    else:
        deploy_to_cloud(args.platform, args.instance_type)

if __name__ == "__main__":
    main()
