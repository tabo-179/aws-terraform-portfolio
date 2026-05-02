import json
import os


def lambda_handler(event, context):
    # インフラ側で設定した環境変数が正しく取れるかテストするためのコードです。
    # 不要になり次第削除して下さい。
    print(f"Table Name: {os.environ.get('dynamodb_table_name')}")
    print(f"Tone: {os.environ.get('summary_tone')}")

    return {
        "statusCode": 200,
        "body": json.dumps("Hello from tech-brief! Infrastructure is ready."),
    }
