# infra/bootstrap/variables.tf

variable "project_name" {
  description = "プロジェクト名"
  type        = string
  validation {
    condition     = can(regex("^[a-z0-9-]+$", var.project_name))
    error_message = "プロジェクト名は小文字、数字、ハイフンのみ使用可能です。"
  }
}

variable "environment" {
  description = "環境名 (dev/prod)"
  type        = string
  default     = "dev" # bootstrapは基本的に共通ですが、環境を入れるなら
}

# 💡 state_bucket_name などの変数は削除！
# 理由は locals 側で project_name を使って作るから。
