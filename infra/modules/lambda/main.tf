# --- ソースコードのZip化 ---
data "archive_file" "lambda_source" {
  type        = "zip"
  source_dir  = "${path.module}/../../../src"
  output_path = "${path.module}/dist/function.zip"
}

# --- CloudWatch Log Group (明示的作成) ---
# Lambda実行時に自動作成されるのを待たず、ここで期間（retention）を制御します
resource "aws_cloudwatch_log_group" "this" {
  # ロググループ名は必ず /aws/lambda/[関数名] にする必要があります
  name              = "/aws/lambda/${var.function_name}"
  retention_in_days = 7  # 7日間で自動削除（コスト削減のガードレール）
}

# --- Lambda関数 ---
resource "aws_lambda_function" "this" {
  function_name = var.function_name
  role          = aws_iam_role.lambda_exec.arn # iam.tf 側のリソースを参照
  handler       = "lambda_function.lambda_handler"
  runtime       = "python3.12"
  memory_size   = var.memory_size

  filename         = data.archive_file.lambda_source.output_path
  source_code_hash = data.archive_file.lambda_source.output_base64sha256

  # ロググループが先に作られるように依存関係を明示
  depends_on = [aws_cloudwatch_log_group.this]

  environment {
    variables = {
      PROJECT_NAME  = var.project_name
      ENVIRONMENT   = var.environment
      AI_MODEL_ID   = var.ai_model_id
      SNS_TOPIC_ARN = var.sns_topic_arn
      # もしDynamoDBテーブル名もPythonで使うなら追加
      # DYNAMODB_TABLE_NAME = var.dynamodb_table_name 
    }
  }
}