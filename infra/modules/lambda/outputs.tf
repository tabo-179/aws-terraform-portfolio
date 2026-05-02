output "function_arn" {
  value       = aws_lambda_function.this.arn
  description = "LambdaのARN（内部の権限設定用）"
}

output "function_name" {
  value       = aws_lambda_function.this.function_name
  description = "Lambdaの名前（目視・テスト用）"
}