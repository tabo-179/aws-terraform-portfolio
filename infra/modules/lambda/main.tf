# --- 必要なものをビルド用フォルダにまとめる ---
resource "null_resource" "lambda_build" {
  triggers = {
    requirements = filesha1("${path.module}/../../../src/requirements.txt")
    # src 配下のすべてのファイルから、「先頭がドットで始まるもの」と「末尾が .example で終わるファイル」を除外して監視
    all_source_files = sha1(join("", [
      for f in fileset("${path.module}/../../../src", "**/*") :
      filesha1("${path.module}/../../../src/${f}")
      if !can(regex("/\\.", f)) && !can(regex("\\.example$", f))
    ]))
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
  role             = aws_iam_role.lambda_exec.arn # iam.tf 側のリソースを参照
  handler          = "main.lambda_handler"        # 動かす関数を指定する（ファイル名.関数名）
  runtime          = "python3.15"
  memory_size      = var.memory_size
  timeout          = var.timeout
  filename         = data.archive_file.lambda_source.output_path
  source_code_hash = data.archive_file.lambda_source.output_base64sha256

  # ロググループが先に作られるように依存関係を明示
  depends_on = [aws_cloudwatch_log_group.this]

  environment {
    variables = {
      PROJECT_NAME               = var.project_name
      ENVIRONMENT                = var.environment        # 開発=dev, 本番=prod
      LAMBDA_ENVIRONMENT         = var.lambda_environment # ローカル=local, 本番=aws
      AI_MODEL_ID                = var.ai_model_id
      SUMMARY_ENABLED            = var.summary_enabled
      SNS_TOPIC_ARN              = var.sns_topic_arn
      DYNAMODB_TABLE_NAME        = var.dynamodb_table_name
      DYNAMODB_TTL_DAYS          = var.dynamodb_ttl_days
      LOG_LEVEL                  = var.log_level
      MAX_PAGES_TO_FETCH         = var.max_pages_to_fetch
      TAG_STR                    = var.tag_str
      ERROR_EMAIL_SUBJECT        = var.error_email_subject
      ENABLE_SUMMARY             = var.enable_summary
      MAX_ARTICLES_TO_POST       = var.max_articles_to_post
      PROCESS_MAX_RETRIES        = var.process_max_retries
      API_MAX_RETRIES            = var.api_max_retries
      SLACK_MAX_RETRIES          = var.slack_max_retries
      SLACK_TIMEOUT              = var.slack_timeout
      SLACK_RETRY_INTERVAL       = var.slack_retry_interval
      SSM_SLACK_WEBHOOK_URL_NAME = var.ssm_slack_webhook_url_name
      SSM_ERROR_MAIL_TO_NAME     = var.ssm_error_mail_to_name
    }
  }
}