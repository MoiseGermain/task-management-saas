# Task Management SaaS Platform

A cloud-native task management application built with Python microservices and deployed on Amazon EKS. This project demonstrates hands-on cloud engineering, infrastructure automation, container orchestration, CI/CD, security, and observability.

The platform consists of three Flask microservices backed by PostgreSQL. Infrastructure is provisioned using Terraform, application deployments are managed with Helm, and GitHub Actions automates testing, container image publishing, and Kubernetes deployments.

## Project Overview

| Attribute | Details |
|---|---|
| Project | Task Management SaaS Platform |
| Architecture | Microservices |
| Cloud Provider | AWS |
| Region | `us-east-1` |
| Container Orchestration | Amazon EKS |
| Infrastructure as Code | Terraform |
| CI/CD | GitHub Actions |
| Monitoring | Prometheus and Grafana |
| Database | PostgreSQL 16 |

### Key Engineering Capabilities

- Designed and implemented three independent Flask microservices.
- Implemented JWT-based authentication and protected API endpoints.
- Containerized services using Docker.
- Provisioned AWS infrastructure using modular Terraform configurations.
- Deployed application workloads to Amazon EKS using Helm.
- Automated testing, image publishing, and deployment using GitHub Actions.
- Integrated GitHub OIDC with AWS IAM for secure CI/CD authentication.
- Implemented Prometheus and Grafana monitoring.
- Configured persistent PostgreSQL storage using Kubernetes persistent volumes.

## Application Screenshots

### Dashboard

![Task Management Dashboard](docs/evidence/application/dashboard-live.png)

### Login

![Application Login](docs/evidence/application/login-live.png)

### Task Management

![Task Details](docs/evidence/application/task-details.png)

## AWS Architecture

![Task Management SaaS AWS Architecture](docs/architecture/aws-task-management-architecture.png)

The architecture illustrates the relationship between the development pipeline, AWS infrastructure, container registry, Kubernetes workloads, database, and monitoring components.

### Application Services

| Service | Responsibility | Port |
|---|---|---:|
| API Gateway | Central API entry point, request routing, JWT validation | 5000 |
| Authentication Service | Registration, login, password hashing, JWT generation | 5001 |
| Task Management Service | Task creation, retrieval, updates, deletion | 5002 |
| PostgreSQL | Persistent application database | 5432 |

The API Gateway independently routes authentication and task requests to their respective backend services.

### Application Functionality

- User registration and login.
- JWT-based authentication.
- Create, retrieve, update, and delete tasks.
- Track pending, in-progress, and completed tasks.
- Search and filter tasks.
- Responsive frontend dashboard.

## Technology Stack

| Category | Technologies |
|---|---|
| Cloud | AWS, Amazon EKS, Amazon ECR, Amazon VPC |
| Backend | Python, Flask, SQLAlchemy |
| Database | PostgreSQL 16 |
| Authentication | JWT, password hashing |
| Containers | Docker, Docker Compose |
| Orchestration | Kubernetes, Amazon EKS |
| Infrastructure as Code | Terraform |
| Deployment | Helm |
| CI/CD | GitHub Actions |
| Identity and Access | AWS IAM, GitHub OIDC |
| Monitoring | Prometheus, Grafana |
| Testing | Pytest, API smoke tests |
| Frontend | HTML, CSS, JavaScript |

## AWS Infrastructure

AWS infrastructure is provisioned through reusable Terraform modules.

### Provisioned Components

- Amazon VPC with public and private subnets.
- Amazon EKS Kubernetes cluster.
- Amazon ECR repositories for the three application services.
- IAM roles for GitHub Actions authentication and deployment.
- EKS managed node group.
- EBS-backed persistent storage for PostgreSQL.

### Infrastructure Configuration

| Component | Configuration |
|---|---|
| AWS Region | `us-east-1` |
| Environment | `dev` |
| VPC CIDR | `10.30.0.0/16` |
| Kubernetes Version | `1.37` |
| Worker Instance Type | `t3.medium` |
| Desired Worker Count | 1 |
| Minimum Worker Count | 0 |
| Maximum Worker Count | 2 |
| PostgreSQL Storage | 8 GiB |
| NAT Gateway | Disabled |

The EKS cluster is configured with public and private subnets. The managed node group is configured to use public subnets. Kubernetes API endpoint access is restricted through a trusted public IP CIDR allowlist.

### Terraform Modules

- `networking`: VPC and subnet infrastructure.
- `ecr`: Container image repositories.
- `eks`: Kubernetes cluster and worker infrastructure.
- `github-actions`: IAM roles and GitHub OIDC integration.

## CI/CD Pipeline

GitHub Actions automates the application delivery process.

The workflow runs on pushes and pull requests targeting `main`. Container image publishing and deployment are triggered by pushes to `main`.

### Pipeline Stages

1. **Automated Testing:** Runs separate Pytest suites for the API Gateway, Authentication Service, and Task Management Service.
2. **Docker Image Build:** Builds a container image for each service.
3. **Amazon ECR Publishing:** Pushes images to ECR using Git commit SHA tags.
4. **AWS Authentication:** Uses GitHub OIDC to assume dedicated AWS IAM roles.
5. **Kubernetes Deployment:** Deploys application updates through Helm.
6. **Deployment Validation:** Checks Kubernetes rollout status.
7. **Post-Deployment Smoke Tests:** Validates application health, registration, authentication, and task operations.

### CI/CD Evidence

![GitHub Actions Workflow](docs/evidence/ci-cd/github-actions-workflow.png)

![GitHub Actions Deployment](docs/evidence/ci-cd/github-actions-deployment.png)

## Monitoring and Observability

Prometheus collects metrics, while Grafana provides dashboards for monitoring and visualization.

### Monitoring Components

- Prometheus metrics collection.
- Service health monitoring.
- Grafana dashboards.
- Kubernetes workload monitoring.

### Monitoring Evidence

**Prometheus Targets**

![Prometheus Targets](docs/evidence/monitoring/prometheus-targets.png)

**Prometheus Metrics**

![Prometheus Metrics](docs/evidence/monitoring/prometheus-metrics.png)

**Grafana Application Metrics**

![Grafana Application Metrics](docs/evidence/monitoring/grafana-application-metrics.png)

**Grafana Service Health**

![Grafana Service Health](docs/evidence/monitoring/grafana-service-health.png)

## Security Implementation

Security controls are implemented across the application and deployment pipeline.

- JWT authentication for protected API requests.
- Password hashing for user credentials.
- AWS IAM roles with scoped permissions.
- GitHub OIDC federation instead of long-lived AWS access keys in CI/CD.
- EKS API endpoint access restricted by trusted IP CIDRs.
- Kubernetes Secrets for application configuration.
- Environment variables for local application secrets.
- Terraform state, plan files, and local variable files excluded from Git.

## Local Development Setup

### Prerequisites

- Windows 11 with Ubuntu WSL or Linux.
- Docker Desktop with WSL integration.
- Git.
- Python 3.12 or later.
- Docker Compose.

### 1. Clone the Repository

```bash
git clone https://github.com/MoiseGermain/task-management-saas.git
cd task-management-saas
```

### 2. Configure Environment Variables

Create a local `.env` file in the repository root.

Required variables:

```dotenv
POSTGRES_PASSWORD=your_postgres_password
JWT_SECRET_KEY=your_jwt_secret
GRAFANA_ADMIN_PASSWORD=your_grafana_password
```

`GRAFANA_ADMIN_USER` defaults to `admin` if not overridden.

Use strong local development values. Never commit `.env` or actual credentials.

### 3. Start the Backend and Monitoring Stack

```bash
docker compose up -d --build
```

### 4. Verify Containers

```bash
docker compose ps
```

### 5. Start the Frontend

In a separate terminal:

```bash
cd frontend
python3 -m http.server 8080
```

### 6. Access the Application

| Component | Local URL |
|---|---|
| Frontend | http://localhost:8080 |
| API Gateway | http://localhost:5000 |
| Authentication Service | http://localhost:5001 |
| Task Service | http://localhost:5002 |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

The frontend communicates with the locally running API Gateway.

## AWS Deployment Guide

The AWS environment is provisioned through Terraform, while application workloads are deployed through Helm.

### Prerequisites

- AWS CLI configured with an authorized IAM identity.
- Terraform installed.
- kubectl installed.
- Helm installed.
- Access to the AWS account and EKS cluster.
- GitHub OIDC configuration and repository variables.
- Required ECR repositories and container images.
- Kubernetes application secrets.

### 1. Configure Terraform

```bash
cd infrastructure/terraform
cp terraform.tfvars.example terraform.tfvars
```

Update the local variables with your AWS configuration and trusted public IP CIDR.

Do not commit `terraform.tfvars`.

### 2. Initialize Terraform

```bash
terraform init
```

### 3. Review the Infrastructure Plan

```bash
terraform plan
```

Review all proposed AWS resource changes before proceeding.

### 4. Provision Infrastructure

```bash
terraform apply
```

### 5. Configure kubectl

```bash
aws eks update-kubeconfig \
  --name task-management-saas-dev \
  --region us-east-1
```

### 6. Create the Kubernetes Namespace and Secrets

The Helm chart references an existing Kubernetes Secret named `task-management-secrets`.

Required secret keys:

| Key | Purpose |
|---|---|
| `POSTGRES_PASSWORD` | PostgreSQL authentication |
| `POSTGRES_PASSWORD_URLENCODED` | URL-encoded database password |
| `JWT_SECRET_KEY` | JWT signing |
| `GRAFANA_ADMIN_PASSWORD` | Grafana administrator password |

Create the namespace:

```bash
kubectl create namespace task-management \
  --dry-run=client -o yaml | kubectl apply -f -
```

Create the Secret using securely supplied values:

```bash
read -rsp "PostgreSQL password: " POSTGRES_PASSWORD
echo

read -rsp "JWT secret key: " JWT_SECRET_KEY
echo

read -rsp "Grafana admin password: " GRAFANA_ADMIN_PASSWORD
echo

POSTGRES_PASSWORD_URLENCODED=$(POSTGRES_PASSWORD="$POSTGRES_PASSWORD" python3 -c \
'import os; from urllib.parse import quote; print(quote(os.environ["POSTGRES_PASSWORD"], safe=""))')

kubectl create secret generic task-management-secrets \
  --namespace task-management \
  --from-literal=POSTGRES_PASSWORD="$POSTGRES_PASSWORD" \
  --from-literal=POSTGRES_PASSWORD_URLENCODED="$POSTGRES_PASSWORD_URLENCODED" \
  --from-literal=JWT_SECRET_KEY="$JWT_SECRET_KEY" \
  --from-literal=GRAFANA_ADMIN_PASSWORD="$GRAFANA_ADMIN_PASSWORD" \
  --dry-run=client -o yaml | kubectl apply -f -

unset POSTGRES_PASSWORD POSTGRES_PASSWORD_URLENCODED
unset JWT_SECRET_KEY GRAFANA_ADMIN_PASSWORD
```

### 7. Deploy Using Helm

```bash
helm upgrade --install task-management \
  ./helm/task-management-saas \
  --namespace task-management \
  --wait \
  --timeout 10m
```

### 8. Verify the Deployment

```bash
kubectl get deployments -n task-management
kubectl get pods -n task-management
kubectl get pvc -n task-management
```

The GitHub Actions workflow also automates Helm deployment and post-deployment validation.

**Important:** AWS deployment requires the appropriate IAM permissions, EKS access configuration, container images, Kubernetes Secrets, and network connectivity. Review Terraform plans before applying infrastructure changes.

## Testing and Validation

Each backend service has an independent Pytest suite.

| Service | Verified Tests |
|---|---:|
| Authentication Service | 7 |
| Task Management Service | 11 |
| API Gateway | 8 |
| **Total** | **26** |

Run tests from each service directory:

```bash
pytest -v
```

### Post-Deployment Smoke Testing

The automated smoke test validates:

- API Gateway health.
- User registration.
- User authentication.
- JWT generation.
- Task creation.
- Task retrieval.

### Testing Evidence

![Authentication Service Tests](docs/evidence/testing/auth-service-tests.png)

![Task Service Tests](docs/evidence/testing/task-service-tests.png)

![API Gateway Tests](docs/evidence/testing/api-gateway-tests.png)

![Docker Compose Health](docs/evidence/testing/docker-compose-health.png)

![API Endpoint Validation](docs/evidence/testing/api-endpoint-validation.png)

![GitHub Actions Smoke Tests](docs/evidence/testing/github-actions-smoke-tests.png)

## Engineering Challenges and Solutions

### Infrastructure Automation

**Challenge:** Managing multiple AWS infrastructure components consistently.

**Solution:** Implemented reusable Terraform modules for networking, ECR, EKS, and GitHub Actions IAM integration.

### Secure CI/CD Authentication

**Challenge:** Avoiding long-lived AWS credentials in automated deployment workflows.

**Solution:** Configured GitHub OIDC federation with dedicated IAM roles for image publishing and Kubernetes deployment.

### Kubernetes Persistent Storage

**Challenge:** Providing persistent database storage inside Kubernetes.

**Solution:** Integrated persistent volume claims with AWS EBS-backed storage through the EBS CSI driver.

### Automated Deployment Validation

**Challenge:** Confirming that application updates work beyond successful container image builds.

**Solution:** Implemented Kubernetes rollout checks and API smoke tests after deployment.

### Microservice Communication

**Challenge:** Coordinating communication between independent backend services.

**Solution:** Implemented an API Gateway that routes authentication and task requests to their respective services.

## Repository Structure

```text
task-management-saas/
├── .github/
│   └── workflows/
│       └── ci.yml
├── docs/
│   ├── architecture/
│   │   └── aws-task-management-architecture.png
│   └── evidence/
│       ├── application/
│       ├── ci-cd/
│       ├── monitoring/
│       └── testing/
├── frontend/
├── helm/
│   └── task-management-saas/
├── infrastructure/
│   ├── database/
│   └── terraform/
│       └── modules/
│           ├── ecr/
│           ├── eks/
│           ├── github-actions/
│           └── networking/
├── monitoring/
│   ├── grafana/
│   └── prometheus/
├── scripts/
│   └── smoke_test.py
├── services/
│   ├── api-gateway/
│   ├── auth-service/
│   └── task-service/
├── docker-compose.yml
└── README.md
```

## Project Status

### Completed

- Three Flask backend microservices.
- PostgreSQL integration.
- JWT authentication.
- Docker containerization.
- Terraform AWS infrastructure.
- Amazon EKS deployment.
- Helm-based application packaging.
- GitHub Actions CI/CD.
- GitHub OIDC integration.
- Prometheus and Grafana monitoring.
- Automated service tests and post-deployment smoke tests.
- Frontend login and task management API integration for local development.
- Architecture and implementation evidence documentation.

### Future Improvements

- Deploy and expose the frontend as part of the AWS application architecture.
- Expand automated integration and end-to-end testing.
- Add more comprehensive application metrics and alerting.
- Improve deployment resilience and infrastructure cost optimization.

## Author

**Moise Germain**

Technology Strategist | Cloud & DevOps Engineering

[GitHub Profile](https://github.com/MoiseGermain)

[Project Repository](https://github.com/MoiseGermain/task-management-saas)
