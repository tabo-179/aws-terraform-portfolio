# --- 1. Lambdaの実行ロール（信頼ポリシー） ---
resource "aws_iam_role" "lambda_exec" {
  name = "${var.function_name}-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action = "sts:AssumeRole"
      Effect = "Allow"
      Principal = {
        Service = "lambda.amazonaws.com"
      }
    }]
  })
}

data "aws_caller_identity" "current" {}
data "aws_region" "current" {}

locals {
  lambda_ssm_parameter_arns = [
    "arn:aws:ssm:${data.aws_region.current.region}:${data.aws_caller_identity.current.account_id}:parameter/${trimprefix(var.ssm_slack_webhook_url_name, "/")}",
    "arn:aws:ssm:${data.aws_region.current.region}:${data.aws_caller_identity.current.account_id}:parameter/${trimprefix(var.ssm_error_mail_to_name, "/")}",
  ]
}

# --- 2. 基本的な実行権限（CloudWatch Logsへの出力） ---
resource "aws_iam_role_policy_attachment" "lambda_basic" {
  role       = aws_iam_role.lambda_exec.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

# --- 3. DynamoDBへのデータ操作権限（実際に使う操作だけに絞る） ---
resource "aws_iam_role_policy" "lambda_dynamodb" {
  name = "${var.function_name}-dynamodb-policy"
  role = aws_iam_role.lambda_exec.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "dynamodb:DescribeTable", # テーブルの存在確認・情報取得
          "dynamodb:PutItem",       # データの保存
          "dynamodb:GetItem",       # データの取得・重複確認 
          "dynamodb:Query",
          "dynamodb:Scan"
        ]
        # 対象テーブルのARNにのみ限定する
        Resource = var.dynamodb_table_arn
      }
    ]
  })
}

# --- 4. SNSへの発行権限 ---
resource "aws_iam_role_policy" "lambda_sns" {
  name = "${var.function_name}-sns-policy"
  role = aws_iam_role.lambda_exec.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = "sns:Publish"
        Resource = var.sns_topic_arn
      }
    ]
  })
}

# BedrockはPoC段階で複数モデルを切り替える想定があるため、モデルARNの制約を緩くしている。
# そのため、この権限は例外として * のまま維持する。
resource "aws_iam_role_policy" "lambda_bedrock" {
  name = "${var.function_name}-bedrock-policy"
  role = aws_iam_role.lambda_exec.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = "bedrock:InvokeModel"
        Resource = "*"
      }
    ]
  })
}

# --- SSMからパラメータを読み取る（対象パラメータだけに限定） ---
resource "aws_iam_role_policy" "lambda_ssm" {
  name = "${var.function_name}-lambda-ssm-read-policy"
  role = aws_iam_role.lambda_exec.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Action = [
        "ssm:GetParameter"
      ]
      Resource = local.lambda_ssm_parameter_arns
    }]
  })
}
