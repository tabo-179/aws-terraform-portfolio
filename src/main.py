import os

import boto3

import config
import logger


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
    app_settings = config.load_config()
    app_logger = logger.setup_logger(app_settings)

    app_logger.info("Lambda handler 実行")
    app_logger.info(f"LAMBDA_ENVIRONMENT={app_settings['LAMBDA_ENVIRONMENT']}")
    for key, value in app_settings.items():
        app_logger.debug(f"キー: {key} / 中身: {value}")


if __name__ == "__main__":
    app_settings = config.load_config()
    app_logger = logger.setup_logger(app_settings)

    app_logger.info("ローカル実行を開始します...")
    app_logger.info(f"LAMBDA_ENVIRONMENT={app_settings['LAMBDA_ENVIRONMENT']}")
    for key, value in app_settings.items():
        app_logger.debug(f"キー: {key} / 中身: {value}")
