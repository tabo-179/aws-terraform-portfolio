# --- 必要なものをビルド用フォルダにまとめる ---
resource "null_resource" "lambda_build" {
  triggers = {
    requirements = filesha1("${path.module}/../../../src/requirements.txt")
    source_code  = filesha1("${path.module}/../../../src/lambda_function.py")
  }

  provisioner "local-exec" {
    command = <<EOT
      rm -rf ${path.module}/build
      mkdir -p ${path.module}/build
      
      # src 配下のファイルをすべてビルド用フォルダにコピー
      cp -r ${path.module}/../../../src/* ${path.module}/build/
      
      # Dockerコンテナ内の pip を使って、requirements.txt のライブラリを同梱する
      pip install -r ${path.module}/../../../src/requirements.txt -t ${path.module}/build/ --upgrade
    EOT
  }
}

# --- ソースコードのZip化 ---
data "archive_file" "lambda_source" {
  type        = "zip"
  source_dir  = "${path.module}/build"
  output_path = "${path.module}/dist/function.zip"
  depends_on  = [null_resource.lambda_build]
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
  function_name    = var.function_name
  role             = aws_iam_role.lambda_exec.arn     # iam.tf 側のリソースを参照
  handler          = "lambda_function.lambda_handler" # 動かす関数を指定する
  runtime          = "python3.15"
  memory_size      = var.memory_size
  timeout          = var.timeout
  filename         = data.archive_file.lambda_source.output_path
  source_code_hash = data.archive_file.lambda_source.output_base64sha256

  # ロググループが先に作られるように依存関係を明示
  depends_on = [aws_cloudwatch_log_group.this]

  environment {
    variables = {
      project_name         = var.project_name
      ENVIRONMENT          = var.environment
      ai_model_id          = var.ai_model_id
      SNS_TOPIC_ARN        = var.sns_topic_arn
      summary_tone         = var.summary_tone
      DYNAMO_DB_TABLE_NAME = var.dynamodb_table_name
      LOG_LEVEL            = var.log_level
      MAX_PAGES_TO_FETCH   = var.max_pages_to_fetch
      TAG_STR              = var.tag_str
      ERROR_EMAIL_SUBJECT  = var.error_email_subject
      ENABLE_SUMMARY       = var.enable_summary
      MAX_ARTICLES_TO_POST = var.max_articles_to_post
      PROCESS_MAX_RETRIES  = var.process_max_retries
      API_MAX_RETRIES      = var.api_max_retries
      SLACK_MAX_RETRIES    = var.slack_max_retries
      SLACK_TIMEOUT        = var.slack_timeout
      SLACK_RETRY_INTERVAL = var.slack_retry_interval
    }
  }
}