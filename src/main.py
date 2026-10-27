import os

import boto3


def lambda_test_ssm():
    # SSMの設定が正しく取れるかテスト
    ssm = boto3.client("ssm")
    response = ssm.get_parameter(
        Name="/tech-brief-dev/ERROR_MAIL_TO",
        WithDecryption=True,
    )
    ssm_value = response["Parameter"]["Value"]
    print(f"ssm_value:{ssm_value}")


def lambda_test_env():
    # 環境変数を取得
    project_name = os.environ.get("PROJECT_NAME")
    print(f"project_name:{project_name}")
    ssm_error_mail_to_name = f"/{os.environ.get('SSM_ERROR_MAIL_TO_NAME')}"
    print(f"ssm_error_mail_to_name:{ssm_error_mail_to_name}")
    # SSM
    ssm = boto3.client("ssm")
    response = ssm.get_parameter(
        Name=ssm_error_mail_to_name,
        WithDecryption=True,
    )
    ssm_value = response["Parameter"]["Value"]
    print(f"ssm_value:{ssm_value}")


def lambda_handler(event, context):
    lambda_test_env()
