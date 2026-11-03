import os
from pathlib import Path

import boto3
from botocore.exceptions import ClientError

import config
import logger
import slack_message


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


def lambda_test_bedrock():
    print("bedrockのテスト")
    client = boto3.client("bedrock-runtime", region_name="ap-northeast-1")
    ai_model_id = os.environ.get("AI_MODEL_ID")

    test_prompt_path = Path(__file__).resolve().parent / "templates" / "test_prompt.txt"
    test_prompt = None
    try:
        test_prompt = test_prompt_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        print(f"ファイルが見つかりません: {test_prompt_path}")
        return
    except Exception as e:
        print(f"ファイル読み込み失敗: {e}")
        return
    # Converse APIの形式にメッセージを格納
    messages = [{"role": "user", "content": [{"text": test_prompt}]}]

    try:
        # APIの呼び出し
        response = client.converse(
            modelId=ai_model_id,
            messages=messages,
            inferenceConfig={
                "maxTokens": 500,  # 出力の最大トークン数
                "temperature": 0.2,  # 0に近いほど事実に基づいたブレのない出力になります
            },
        )
        # 結果（要約文）の取り出し
        summary = response["output"]["message"]["content"][0]["text"]
        return summary
    except ClientError as e:
        print(f"エラーが発生しました: {e.response['Error']['Message']}")
        return None


def lambda_handler(event, context):
    app_settings = config.load_config()
    app_logger = logger.setup_logger(app_settings)
    app_logger.info("Lambda handler 実行")
    app_logger.info(f"LAMBDA_ENVIRONMENT={app_settings['LAMBDA_ENVIRONMENT']}")

    articles = [
        {
            "id": "111",
            "title": "Pythonの便利な使い方",
            "url": "https://qiita.com/example",
            "created_at": "2026-11-02T10:00:00+09:00",
            "summary": "Pythonの便利な使い方を紹介した記事です。",
        },
        {
            "id": "222",
            "title": "タイトル2",
            "url": "example",
            "created_at": "2026-11-03T10:00:00+09:00",
            "summary": "要約2",
        },
    ]
    message: str = slack_message.create_main_message(articles)
    app_logger.info(message)


if __name__ == "__main__":
    app_settings = config.load_config()
    app_logger = logger.setup_logger(app_settings)
    app_logger.info("ローカル実行を開始します...")
    app_logger.info(f"LAMBDA_ENVIRONMENT={app_settings['LAMBDA_ENVIRONMENT']}")

    articles = [
        {
            "id": "111",
            "title": "Pythonの便利な使い方",
            "url": "https://qiita.com/example",
            "created_at": "2026-11-02T10:00:00+09:00",
            "summary": "Pythonの便利な使い方を紹介した記事です。",
        },
        {
            "id": "222",
            "title": "タイトル2",
            "url": "example",
            "created_at": "2026-11-03T10:00:00+09:00",
            "summary": "要約2",
        },
    ]
    message: str = slack_message.create_main_message(articles)
    app_logger.info(message)
