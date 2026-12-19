provider "aws" {
  region  = var.aws_region
  profile = var.aws_profile

  default_tags {
    tags = {
      Project     = "task-management-saas"
      Environment = var.environment
      ManagedBy   = "Terraform"
    }
  }
}
