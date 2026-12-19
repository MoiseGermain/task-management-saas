output "repository_urls" {
  description = "ECR repository URLs by service."
  value = {
    for service, repository in aws_ecr_repository.service :
    service => repository.repository_url
  }
}

output "repository_arns" {
  description = "ECR repository ARNs by service."
  value = {
    for service, repository in aws_ecr_repository.service :
    service => repository.arn
  }
}
