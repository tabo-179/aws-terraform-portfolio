# --- ソースコードのZip化 ---
data "archive_file" "lambda_source" {
  type        = "zip"
  source_dir  = "${path.module}/../../../src"
  output_path = "${path.module}/dist/function.zip" # Lambdaデプロイ用のzipのパス指定
}

# --- CloudWatch Log Group (明示的作成) ---
# Lambda実行時に自動作成されるのを待たず、ここで期間（retention）を制御します
resource "aws_cloudwatch_log_group" "this" {
  # ロググループ名は必ず /aws/lambda/[関数名] にする必要があります
  name              = "/aws/lambda/${var.function_name}"
  retention_in_days = 7 # 7日間で自動削除（コスト削減のガードレール）
}

# --- Lambda関数 ---
resource "aws_lambda_function" "this" {
  function_name = var.function_name
  role          = aws_iam_role.lambda_exec.arn     # iam.tf 側のリソースを参照
  handler       = "lambda_function.lambda_handler" # 動かす関数を指定する
  runtime       = "python3.12"
  memory_size   = var.memory_size

  filename         = data.archive_file.lambda_source.output_path
  source_code_hash = data.archive_file.lambda_source.output_base64sha256

  # ロググループが先に作られるように依存関係を明示
  depends_on = [aws_cloudwatch_log_group.this]

  environment {
    variables = {
      project_name         = var.project_name
      ENVIRONMENT          = var.environment
      ai_model_id          = var.ai_model_id
      sns_topic_arn        = var.sns_topic_arn
      target_rss_url       = var.target_rss_url
      summary_tone         = var.summary_tone
      DYNAMODB_TABLE_NAME  = var.dynamodb_table_name
      LOG_LEVEL            = var.log_level
      MAX_PAGES_TO_FETCH   = var.max_pages_to_fetch
      TAG_STR              = var.tag_str
      ERROR_EMAIL_SUBJECT  = var.error_email_subject
      MAX_RETRY_COUNT      = var.max_retry_count
      ENABLE_SUMMARY       = var.enable_summary
      TABLE_NAME           = var.dynamodb_table_name
      API_MAX_RETRIES      = var.api_max_retries
      MAX_ARTICLES_TO_POST = var.max_articles_to_post
      SLACK_TIMEOUT        = var.slack_timeout
      SLACK_MAX_RETRIES    = var.slack_max_retries
      SLACK_RETRY_INTERVAL = var.slack_retry_interval
    }
  }
}