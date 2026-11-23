# 1. Terraform自体の設定（バージョン固定とBackend）
terraform {
  required_version = "~> 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0" # AWS Providerの6.x系を許可
    }
  }
}

# 2. プロバイダー設定
provider "aws" {
  region  = "ap-northeast-1"
  profile = "sso-admin"
  # 全リソースに付与されるタグ
  default_tags {
    tags = local.common_tags
  }
}

# ----------------------------------------------------------------
# モジュールの呼び出し
# ----------------------------------------------------------------

# --- 1. SNS ---
module "sns" {
  source             = "../../modules/sns"
  topic_name         = local.sns_topic_name
  notification_email = var.notification_email
}

# --- 2. DynamoDB ---
module "dynamodb" {
  source     = "../../modules/dynamodb"
  table_name = local.dynamodb_table_name
}

# --- AWS SSM（AWS Systems Manager） ---
module "ssm" {
  source = "../../modules/ssm"
  # 対象モジュール側で定義した変数名 = localsで定義した変数名
  ssm_parameter_name_slack_webhook  = local.ssm_slack_webhook_url_name
  ssm_parameter_value_slack_webhook = var.slack_webhook_url
  ssm_parameter_name_error_mail_to  = local.ssm_error_mail_to_name
  ssm_parameter_value_error_mail_to = var.error_mail_to
}

# --- 3. Lambda (統合版) ---
module "lambda" {
  source = "../../modules/lambda"

  function_name      = local.lambda_function_name
  environment        = var.environment
  lambda_environment = var.lambda_environment
  project_name       = var.project_name
  memory_size        = var.lambda_memory_size
  timeout            = var.lambda_timeout
  ai_model_id        = var.ai_model_id
  summary_enabled    = var.summary_enabled

  # SMSパラメータ名
  ssm_slack_webhook_url_name = local.ssm_slack_webhook_url_name
  ssm_error_mail_to_name     = local.ssm_error_mail_to_name

  # SNSモジュールからARNを受け取る
  sns_topic_arn = module.sns.topic_arn

  # DynamoDBモジュールからARNと名前を受け取る
  dynamodb_table_arn  = module.dynamodb.table_arn
  dynamodb_table_name = module.dynamodb.table_name

  # 個別定義の環境変数を追加
  dynamodb_ttl_days    = var.dynamodb_ttl_days
  log_level            = var.log_level
  max_pages_to_fetch   = var.max_pages_to_fetch
  tag_str              = var.tag_str
  error_email_subject  = var.error_email_subject
  enable_summary       = var.enable_summary
  max_articles_to_post = var.max_articles_to_post
  process_max_retries  = var.process_max_retries
  api_max_retries      = var.api_max_retries
  slack_max_retries    = var.slack_max_retries
  slack_timeout        = var.slack_timeout
  slack_retry_interval = var.slack_retry_interval
}

# --- Eventbridge ---
module "eventbridge" {
  source = "../../modules/eventbridge"

  lambda_function_arn  = module.lambda.function_arn
  lambda_function_name = module.lambda.function_name
  schedule_expression  = "cron(0 9 * * ? *)" # 例えば毎日午前9時（JTC/UTCの考慮は必要）
}