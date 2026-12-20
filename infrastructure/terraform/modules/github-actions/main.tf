data "aws_caller_identity" "current" {}

data "aws_iam_policy_document" "github_trust" {
  statement {
    effect  = "Allow"
    actions = ["sts:AssumeRoleWithWebIdentity"]

    principals {
      type        = "Federated"
      identifiers = [aws_iam_openid_connect_provider.github.arn]
    }

    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:aud"
      values   = ["sts.amazonaws.com"]
    }

    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:sub"
      values = [
        "repo:${var.github_owner}@${var.github_owner_id}/${var.github_repository}@${var.github_repository_id}:ref:refs/heads/main"
      ]
    }
  }
}

resource "aws_iam_openid_connect_provider" "github" {
  url = "https://token.actions.githubusercontent.com"

  client_id_list = [
    "sts.amazonaws.com"
  ]

  tags = {
    Name    = "${var.project_name}-github-actions-oidc"
    Project = var.project_name
  }
}

resource "aws_iam_role" "github_actions" {
  name                 = "${var.project_name}-github-actions-ecr"
  assume_role_policy   = data.aws_iam_policy_document.github_trust.json
  max_session_duration = 3600

  tags = {
    Name    = "${var.project_name}-github-actions-ecr"
    Project = var.project_name
  }
}

data "aws_iam_policy_document" "ecr_push" {
  statement {
    sid       = "ECRAuthorization"
    effect    = "Allow"
    actions   = ["ecr:GetAuthorizationToken"]
    resources = ["*"]
  }

  statement {
    sid    = "ECRImagePublishing"
    effect = "Allow"

    actions = [
      "ecr:BatchCheckLayerAvailability",
      "ecr:BatchGetImage",
      "ecr:CompleteLayerUpload",
      "ecr:InitiateLayerUpload",
      "ecr:PutImage",
      "ecr:UploadLayerPart"
    ]

    resources = var.ecr_repository_arns
  }
}

resource "aws_iam_policy" "ecr_push" {
  name        = "${var.project_name}-github-actions-ecr-push"
  description = "Allow GitHub Actions to publish images to project ECR repositories."
  policy      = data.aws_iam_policy_document.ecr_push.json
}

resource "aws_iam_role_policy_attachment" "ecr_push" {
  role       = aws_iam_role.github_actions.name
  policy_arn = aws_iam_policy.ecr_push.arn
}

# Dedicated GitHub Actions role for EKS deployments.
resource "aws_iam_role" "eks_deploy" {
  name                 = "${var.project_name}-github-actions-deploy"
  assume_role_policy   = data.aws_iam_policy_document.github_trust.json
  max_session_duration = 3600

  tags = {
    Name    = "${var.project_name}-github-actions-deploy"
    Project = var.project_name
  }
}

data "aws_iam_policy_document" "eks_describe" {
  statement {
    sid     = "DescribeEKSCluster"
    effect  = "Allow"
    actions = ["eks:DescribeCluster"]
    resources = [
      "arn:aws:eks:${var.aws_region}:${data.aws_caller_identity.current.account_id}:cluster/${var.project_name}-${var.environment}"
    ]
  }
}

resource "aws_iam_policy" "eks_describe" {
  name        = "${var.project_name}-github-actions-eks-describe"
  description = "Allow GitHub Actions to retrieve EKS cluster connection information."
  policy      = data.aws_iam_policy_document.eks_describe.json
}

resource "aws_iam_role_policy_attachment" "eks_describe" {
  role       = aws_iam_role.eks_deploy.name
  policy_arn = aws_iam_policy.eks_describe.arn
}
