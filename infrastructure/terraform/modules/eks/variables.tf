variable "project_name" {
  description = "Project name."
  type        = string
}

variable "environment" {
  description = "Deployment environment."
  type        = string
}

variable "kubernetes_version" {
  description = "Kubernetes version for EKS."
  type        = string
  default     = "1.37"
}

variable "cluster_subnet_ids" {
  description = "Public and private subnet IDs for the EKS control plane."
  type        = list(string)
}

variable "node_subnet_ids" {
  description = "Public subnet IDs for worker nodes."
  type        = list(string)
}

variable "cluster_endpoint_public_access_cidrs" {
  description = "CIDR ranges allowed to access the public Kubernetes API endpoint."
  type        = list(string)

  validation {
    condition     = length(var.cluster_endpoint_public_access_cidrs) > 0
    error_message = "At least one trusted public IP CIDR must be specified."
  }
}

variable "instance_types" {
  description = "EC2 instance types for the managed node group."
  type        = list(string)
  default     = ["t3.medium"]
}

variable "desired_size" {
  description = "Desired worker node count."
  type        = number
  default     = 1
}

variable "min_size" {
  description = "Minimum worker node count."
  type        = number
  default     = 0
}

variable "max_size" {
  description = "Maximum worker node count."
  type        = number
  default     = 2
}

variable "github_actions_deploy_role_arn" {
  description = "IAM role ARN used by GitHub Actions to deploy into the application namespace."
  type        = string
}
