# 1. Terraform自体の設定（バージョン固定とBackend）
terraform {
  required_version = "~> 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

# 2. プロバイダー設定
provider "aws" {
  region  = "ap-northeast-1"
  profile = "sso-admin"
}

# ----------------------------------------------------------------
# モジュールの呼び出し
# ----------------------------------------------------------------

# --- 1. SNS ---
module "sns" {
  source     = "../../modules/sns"
  topic_name = local.sns_topic_name
  tags       = local.common_tags
}

# --- 2. DynamoDB ---
module "dynamodb" {
  source     = "../../modules/dynamodb"
  table_name = local.dynamodb_table_name
  tags       = local.common_tags
}

# --- 3. Lambda (統合版) ---
module "lambda" {
  source = "../../modules/lambda"

  function_name = local.lambda_function_name
  environment   = var.environment
  project_name  = var.project_name
  memory_size   = var.lambda_memory_size
  ai_model_id   = var.ai_model_id

  # SNSモジュールからARNを受け取る
  sns_topic_arn = module.sns.topic_arn

  tags = local.common_tags
}
