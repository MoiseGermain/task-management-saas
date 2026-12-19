variable "project_name" {
  description = "Project name used in ECR repository names."
  type        = string
}

variable "environment" {
  description = "Deployment environment."
  type        = string
}

variable "services" {
  description = "Application service names."
  type        = set(string)
}

variable "image_retention_count" {
  description = "Number of tagged images to retain per repository."
  type        = number
  default     = 10
}
