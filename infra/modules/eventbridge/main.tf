# --- 1. EventBridge ルール（スケジュールの定義） ---
resource "aws_cloudwatch_event_rule" "this" {
  name                = "tech-brief-dev-summarizer-sched" # 命名規則準拠
  description         = "Lambdaを定期実行するためのスケジュールルール"
  schedule_expression = var.schedule_expression
  state               = "DISABLED" # EventBridgeのステータスを無効にする（起動しなくなる）
}

# --- 2. EventBridge ターゲット（呼び出すリソースの指定） ---
resource "aws_cloudwatch_event_target" "lambda" {
  rule      = aws_cloudwatch_event_rule.this.name
  target_id = "TriggerSummarizerLambda"
  arn       = var.lambda_function_arn
}

# --- 3. Lambdaリソースポリシー（EventBridgeからの起動を許可） ---
# これを忘れると、EventBridgeは「呼ぼうとしたけどLambdaに拒否された」状態になります
resource "aws_lambda_permission" "allow_eventbridge" {
  statement_id  = "AllowExecutionFromEventBridge"
  action        = "lambda:InvokeFunction"
  function_name = var.lambda_function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.this.arn
}