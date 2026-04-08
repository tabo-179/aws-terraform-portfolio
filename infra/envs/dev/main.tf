# 1. プロバイダー設定（SSOプロファイルを指定）
provider "aws" {
  region  = "ap-northeast-1"
  profile = "sso-admin" # あなたのSSOプロファイル名
}

# 2. Terraform自体の設定（Backendはここに書く）
terraform {
  required_version = "~> 1.0" # Terraformのバージョン固定
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

# 3. モジュールの呼び出し（ここにリソースを並べていく）
# 例: 
# module "dynamodb" {
#   source     = "../../modules/dynamodb"
#   table_name = local.dynamodb_table_name
#   tags       = local.common_tags
# }
