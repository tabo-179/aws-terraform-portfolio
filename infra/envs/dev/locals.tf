locals {
  # 命名規則：[プロジェクト名]-[環境]
  name_prefix = "${var.project_name}-${var.environment}"

  # 各リソースの物理名を自動組み立て
  # これにより、個別の名前を tfvars に書く必要がなくなります
  dynamodb_table_name  = "${local.name_prefix}-articles"
  lambda_function_name = "${local.name_prefix}-summarizer"
  sns_topic_name       = "${local.name_prefix}-notification"

  # 共通タグ（運用管理用）
  common_tags = {
    Project     = var.project_name
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}
