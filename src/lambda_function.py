import json
import os
from pathlib import Path

import boto3


def lambda_handler(event, context):
    # SSMの設定が正しく取れるかテスト
    ssm = boto3.client("ssm", region_name="ap-northeast-1")
    response = ssm.get_parameter(
        Name="/tech-brief-dev/ERROR_MAIL_TO",
        WithDecryption=True,
    )
    ssm_value = response["Parameter"]["Value"]
    print(f"ssm_value:{ssm_value}")

    # インフラ側で設定した環境変数が正しく取れるかテストするためのコードです。
    # 不要になり次第削除して下さい。
    print(f"project_name: {os.environ.get('project_name')}")
    print(f"ENVIRONMENT : {os.environ.get('ENVIRONMENT')}")
    print(f"ai_model_id : {os.environ.get('ai_model_id')}")
    print(f"sns_topic_arn: {os.environ.get('sns_topic_arn')}")
    print(f"summary_tone: {os.environ.get('summary_tone')}")
    print(f"DYNAMODB_TABLE_NAME: {os.environ.get('DYNAMODB_TABLE_NAME')}")
    print(f"LOG_LEVEL: {os.environ.get('LOG_LEVEL')}")
    print(f"MAX_PAGES_TO_FETCH: {os.environ.get('MAX_PAGES_TO_FETCH')}")
    print(f"TAG_STR: {os.environ.get('TAG_STR')}")
    print(f"ERROR_EMAIL_SUBJECT: {os.environ.get('ERROR_EMAIL_SUBJECT')}")
    print(f"MAX_RETRY_COUNT: {os.environ.get('MAX_RETRY_COUNT')}")
    print(f"ENABLE_SUMMARY: {os.environ.get('ENABLE_SUMMARY')}")
    print(f"TABLE_NAME: {os.environ.get('TABLE_NAME')}")
    print(f"API_MAX_RETRIES: {os.environ.get('API_MAX_RETRIES')}")
    print(f"MAX_ARTICLES_TO_POST: {os.environ.get('MAX_ARTICLES_TO_POST')}")
    print(f"SLACK_TIMEOUT: {os.environ.get('SLACK_TIMEOUT')}")
    print(f"SLACK_MAX_RETRIES: {os.environ.get('SLACK_MAX_RETRIES')}")
    print(f"SLACK_RETRY_INTERVAL: {os.environ.get('SLACK_RETRY_INTERVAL')}")

    template_path1 = Path(__file__).resolve().parent / "templates" / "summary_prompt.txt"

    print(f"template_path1={template_path1}")

    try:
        content = template_path1.read_text(encoding="utf-8")
        print("ファイル読み込み成功")
        print("--- ファイル内容 ---")
        print(content)
        print("--- ここまで ---")
    except FileNotFoundError:
        print(f"ファイルが見つかりません: {template_path1}")
    except Exception as e:
        print(f"ファイル読み込み失敗: {e}")

    return {
        "statusCode": 200,
        "body": json.dumps("Hello from tech-brief! Infrastructure is ready."),
    }
