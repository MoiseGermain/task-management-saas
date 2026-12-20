output "github_actions_role_arn" {
  description = "IAM role ARN assumed by GitHub Actions through OIDC."
  value       = aws_iam_role.github_actions.arn
}

output "github_oidc_provider_arn" {
  description = "GitHub Actions OIDC provider ARN."
  value       = aws_iam_openid_connect_provider.github.arn
}

output "github_actions_deploy_role_arn" {
  description = "IAM role ARN used by GitHub Actions for EKS deployments."
  value       = aws_iam_role.eks_deploy.arn
}
