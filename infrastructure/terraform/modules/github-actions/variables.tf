variable "project_name" {
  description = "Project name used for IAM resource naming."
  type        = string
}

variable "github_owner" {
  description = "GitHub repository owner."
  type        = string
}

variable "github_repository" {
  description = "GitHub repository name."
  type        = string
}

variable "ecr_repository_arns" {
  description = "ECR repository ARNs GitHub Actions can publish to."
  type        = list(string)
}


variable "github_owner_id" {
  description = "Immutable GitHub owner ID."
  type        = string
}

variable "github_repository_id" {
  description = "Immutable GitHub repository ID."
  type        = string
}

variable "aws_region" {
  description = "AWS region containing the EKS cluster."
  type        = string
}

variable "environment" {
  description = "Deployment environment."
  type        = string
}
