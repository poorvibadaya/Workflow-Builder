# Kubernetes Deployment

This directory contains Kubernetes manifests for deploying the Workflow Builder application.

## Prerequisites

- Kubernetes cluster (minikube, GKE, EKS, etc.)
- kubectl configured to connect to your cluster
- Docker images built and pushed to a registry (or use local images with minikube)

## Setup

1. Build and push Docker images:
```bash
# Build images
docker build -t workflow-backend:latest ./backend
docker build -t workflow-frontend:latest ./frontend

# For minikube, load images directly
minikube image load workflow-backend:latest
minikube image load workflow-frontend:latest

# For cloud clusters, push to registry
# docker tag workflow-backend:latest your-registry/workflow-backend:latest
# docker push your-registry/workflow-backend:latest
```

2. Update secrets with your API keys:
```bash
# Edit docker/k8s/secrets.yaml with your actual API keys
# Or create secrets manually:
kubectl create secret generic api-keys \
  --from-literal=openai-api-key='your_key' \
  --from-literal=google-api-key='your_key' \
  --from-literal=serpapi-api-key='your_key' \
  --from-literal=brave-api-key='your_key' \
  -n workflow-builder
```

3. Apply manifests:
```bash
kubectl apply -f docker/k8s/namespace.yaml
kubectl apply -f docker/k8s/postgres.yaml
kubectl apply -f docker/k8s/secrets.yaml
kubectl apply -f docker/k8s/backend.yaml
kubectl apply -f docker/k8s/frontend.yaml
```

4. Check status:
```bash
kubectl get pods -n workflow-builder
kubectl get services -n workflow-builder
```

5. Access the application:
```bash
# Get frontend service external IP
kubectl get svc frontend -n workflow-builder

# For minikube, use:
minikube service frontend -n workflow-builder
```

## Monitoring (Optional)

To add Prometheus and Grafana monitoring, see the monitoring directory for additional manifests.

## Logging (Optional)

For ELK Stack setup, refer to the logging directory for configuration files.

