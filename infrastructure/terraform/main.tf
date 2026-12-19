module "networking" {
  source = "./modules/networking"

  project_name       = "task-management-saas"
  environment        = var.environment
  vpc_cidr           = var.vpc_cidr
  enable_nat_gateway = var.enable_nat_gateway
}

module "ecr" {
  source = "./modules/ecr"

  project_name = "task-management-saas"
  environment  = var.environment

  services = toset([
    "auth-service",
    "task-service",
    "api-gateway"
  ])
}

module "eks" {
  source = "./modules/eks"

  project_name = "task-management-saas"
  environment  = var.environment
  cluster_subnet_ids = concat(
    module.networking.public_subnet_ids,
    module.networking.private_subnet_ids
  )
  node_subnet_ids = module.networking.public_subnet_ids

  cluster_endpoint_public_access_cidrs = var.cluster_endpoint_public_access_cidrs

  kubernetes_version = "1.37"
  instance_types     = ["t3.medium"]

  min_size     = 0
  desired_size = 1
  max_size     = 2
}
