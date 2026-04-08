locals {
  # 命名規則 [プロジェクト名]-[環境]-[役割] をここで強制
  derived_bucket_name = "${var.project_name}-${var.environment}-tfstate"
  derived_table_name  = "${var.project_name}-${var.environment}-tfstate-lock"
}
