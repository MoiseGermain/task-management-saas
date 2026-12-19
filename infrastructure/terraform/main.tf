module "networking" {
  source = "./modules/networking"

  project_name       = "task-management-saas"
  environment        = var.environment
  vpc_cidr           = var.vpc_cidr
  enable_nat_gateway = var.enable_nat_gateway
}
