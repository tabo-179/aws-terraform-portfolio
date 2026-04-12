# --- ソースコードのZip化 ---
data "archive_file" "lambda_source" {
  type        = "zip"
  source_dir  = "${path.module}/../../../src"
  output_path = "${path.module}/dist/function.zip"
}

# --- Lambda関数 ---
resource "aws_lambda_function" "this" {
  function_name = var.function_name
  role          = aws_iam_role.lambda_exec.arn
  handler       = "lambda_function.lambda_handler"
  runtime       = "python3.12"
  memory_size   = var.memory_size

  filename         = data.archive_file.lambda_source.output_path
  source_code_hash = data.archive_file.lambda_source.output_base64sha256

  # Python側で使う「環境変数」をここに集約
  environment {
    variables = {
      PROJECT_NAME  = var.project_name
      ENVIRONMENT   = var.environment
      AI_MODEL_ID   = var.ai_model_id
      SNS_TOPIC_ARN = var.sns_topic_arn # SNS連携用に追加
    }
  }

  tags = var.tags
}

# --- IAMロール (最小構成) ---
resource "aws_iam_role" "lambda_exec" {
  name = "${var.function_name}-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action    = "sts:AssumeRole"
      Effect    = "Allow"
      Principal = { Service = "lambda.amazonaws.com" }
    }]
  })
}

# 基本的なログ出力権限（CloudWatch Logs用）
resource "aws_iam_role_policy_attachment" "lambda_logs" {
  role       = aws_iam_role.lambda_exec.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

# SNSへメッセージを送るための権限を付与
resource "aws_iam_role_policy" "lambda_sns_publish" {
  name = "${var.function_name}-sns-publish"
  role = aws_iam_role.lambda_exec.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action   = "sns:Publish"
      Effect   = "Allow"
      Resource = var.sns_topic_arn # 特定のSNSトピックに限定
    }]
  })
}
