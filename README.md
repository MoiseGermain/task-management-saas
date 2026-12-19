# Task Management SaaS Platform

A cloud-native task management application built to demonstrate AWS, Kubernetes, Terraform, Docker, and DevOps engineering practices.

## Architecture

The platform consists of three microservices:

- **Authentication Service:** User registration, login, password hashing, and JWT authentication.
- **Task Management Service:** Create, retrieve, update, delete, and track tasks.
- **API Gateway:** Central entry point for routing requests to backend services.

## Technology Stack

- AWS and Amazon EKS
- Terraform
- Docker
- Kubernetes and Helm
- Python Flask
- PostgreSQL
- GitHub Actions
- Amazon ECR
- Prometheus and Grafana

## Repository Structure

```text
services/
  auth-service/
  task-service/
  api-gateway/
infrastructure/
  terraform/
helm/
  task-management-saas/
monitoring/
docs/
.github/
  workflows/


```

## Deployment Region

AWS region: `us-east-1`

## Project Status

Development has not started.
