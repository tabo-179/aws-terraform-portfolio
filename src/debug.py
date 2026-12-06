import json
import os
import time
import urllib.request
from pathlib import Path

import boto3
import requests

import bedrock_client
import qiita_client
import slack_notifier
import storage.article_processor as article_processor
import storage.dynamodb_client as dynamodb_client
import storage.tsv_client as tsv_client


def lambda_test_ssm():
    # SSMの設定が正しく取れるかテスト
    ssm = boto3.client("ssm", region_name="ap-northeast-1")
    response = ssm.get_parameter(
        Name="/tech-brief-dev/ERROR_MAIL_TO",
        WithDecryption=True,
    )
    ssm_value = response["Parameter"]["Value"]
    print(f"ssm_value:{ssm_value}")


def lambda_test_env():
    # 環境変数を取得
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
    print(f"API_MAX_RETRIES: {os.environ.get('API_MAX_RETRIES')}")
    print(f"MAX_ARTICLES_TO_POST: {os.environ.get('MAX_ARTICLES_TO_POST')}")
    print(f"SLACK_TIMEOUT: {os.environ.get('SLACK_TIMEOUT')}")
    print(f"SLACK_MAX_RETRIES: {os.environ.get('SLACK_MAX_RETRIES')}")
    print(f"SLACK_RETRY_INTERVAL: {os.environ.get('SLACK_RETRY_INTERVAL')}")


def lambda_test_read_file():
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


def calculate_ttl(ttl_days=0, ttl_hours=0, ttl_minutes=0):
    """
    現在時刻を基準に、指定した日数・時間・分後の
    Unixタイムスタンプ（秒）を返す。

    Args:
        ttl_days (int): 有効期限までの日数
        ttl_hours (int): 有効期限までの時間
        ttl_minutes (int): 有効期限までの分数

    Returns:
        int: 有効期限を表すUnixタイムスタンプ（秒）
    """
    return int(time.time()) + (ttl_days * 24 * 60 * 60 + ttl_hours * 60 * 60 + ttl_minutes * 60)


def lambda_test_db_save():
    table_name = os.environ.get("DYNAMODB_TABLE_NAME")
    print(f"DB保存開始：{table_name}")

    ttl_days = 0
    ttl_hours = 3
    expires_at = calculate_ttl(ttl_days, ttl_hours)

    dynamodb = boto3.resource("dynamodb", region_name="ap-northeast-1")
    table = dynamodb.Table(table_name)

    table.put_item(
        Item={
            "article_id": "article-001",
            "title": "記事タイトル",
            "url": "仮URL",
            "created_at": "2026-09-11T12:50:24.099120",
            "summary": "要約の中身",
            "expires_at": expires_at,
        }
    )
    print("データを保存しました")


def lambda_test_db_read():
    table_name = os.environ.get("DYNAMO_DB_TABLE_NAME")
    print(f"DB読み込み開始：{table_name}")

    dynamodb = boto3.resource("dynamodb", region_name="ap-northeast-1")
    table = dynamodb.Table(table_name)

    response = table.get_item(Key={"article_id": "article-001"})
    item = response.get("Item")
    if item:
        print("データが見つかりました")
        print(item)
    else:
        print("データが見つかりません")


def lambda_test_slack_post():
    ssm = boto3.client("ssm", region_name="ap-northeast-1")
    result = ssm.get_parameter(
        Name="/tech-brief-dev/SLACK_WEBHOOK_URL",
        WithDecryption=True,
    )
    slack_url = result["Parameter"]["Value"]
    print("slackテスト投稿")
    message = {"text": "Lambdaからのテスト投稿"}

    req = urllib.request.Request(
        slack_url,
        data=json.dumps(message).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urllib.request.urlopen(req, timeout=10) as response:
        result = response.read().decode("utf-8")
        print(result)


def lambda_test_sns_send(event):
    sns = boto3.client("sns", region_name="ap-northeast-1")
    print("SNSからのテスト発信")

    if event.get("notify"):
        sns.publish(
            TopicArn=os.environ["SNS_TOPIC_ARN"],
            Subject="通知",
            Message="SNSからのテストメッセージ",
        )

    return {"statusCode": 200}


def lambda_test_api():
    print("APIのテスト")
    tag_str = os.environ.get("TAG_STR")
    max_pages_to_fetch = int(os.environ.get("MAX_PAGES_TO_FETCH"))
    api_max_retries = int(os.environ.get("API_MAX_RETRIES"))  # 環境変数経由で取得すると文字列になる

    url = f"https://qiita.com/api/v2/tags/{tag_str}/items"
    params = {"page": max_pages_to_fetch}

    exec_retry_count = 0
    while exec_retry_count < api_max_retries:
        try:
            response = requests.get(url, params=params, timeout=10)
            if response.status_code >= 500:
                print(
                    f"APIエラー: status code {response.status_code}. "
                    f"リトライ ({exec_retry_count + 1}/{api_max_retries})..."
                )
                exec_retry_count += 1
                time.sleep(2**exec_retry_count)
                continue
            response.raise_for_status()
            # Qiita APIはリストを直接返すため、そのまま返す
            return response.json()  # <class 'list'>
        except (requests.exceptions.RequestException, ValueError) as e:
            exec_retry_count += 1
            if exec_retry_count >= api_max_retries:
                print(f"{api_max_retries}回リトライしましたが失敗しました。エラー内容：{e}")
                raise
            print(
                f"APIリクエストで失敗しました。リトライします：{exec_retry_count}/{api_max_retries}"
            )
            time.sleep(2**exec_retry_count)
    raise requests.exceptions.RequestException("指定のリトライ回数を超えました。")


def lambda_handler(event, context):
    articles = lambda_test_api()
    max_articles_to_post = int(os.environ.get("MAX_ARTICLES_TO_POST"))
    for idx, article in enumerate(articles[:max_articles_to_post]):
        article = articles[idx]
        processed_article = {
            "id": article.get("id"),
            "title": article.get("title"),
            "url": article.get("url"),
            "summary": "要約テスト",
        }
        print(
            f"{idx}件目："
            f"id={processed_article['id']}, title={processed_article['title']}, "
            f"url={processed_article['url']}, summary={processed_article['summary']}"
        )


def show_app_settings(app_settings):
    for key, value in app_settings.items():
        print(f"{key}: {value}")


def lambda_test_local_tsv(app_settings, app_logger):
    tsv_client.initialize_tsv(app_settings)

    article_id = "12345"
    article = {
        "article_id": article_id,
        "title": "TSV動作確認用の記事",
        "url": "https://qiita.com/test/items/12345",
        "created_at": "2026-11-05T10:00:00+09:00",
        "summary": "TSVクライアントの動作確認です。",
        "expires_at": "1793850000",
    }

    # 記事IDの存在確認
    exists = tsv_client.exists_article(article_id, app_settings)
    app_logger.info(f"記事の存在確認: {exists}")
    if not exists:
        # 記事の保存
        tsv_client.save_article(article, app_settings)

    # TSVファイルの読み込み
    articles = tsv_client.read_tsv(app_settings)
    app_logger.info("読み込んだ記事:")
    app_logger.info(articles)


def lambda_test_local_articles(app_settings, app_logger):
    articles = [
        {
            "article_id": "11111",
            "title": "TSV動作確認用の記事",
            "url": "https://qiita.com/test/items/12345",
            "created_at": "2026-11-05T10:00:00+09:00",
            "summary": "TSVクライアントの動作確認です。",
        },
    ]

    exists_article_method = tsv_client.exists_article
    save_article_method = tsv_client.save_article
    saved_articles = article_processor.process_articles(
        articles,
        exists_article=exists_article_method,
        save_article=save_article_method,
        app_settings=app_settings,
        app_logger=app_logger,
    )
    app_logger.info(f"保存した件数：{len(saved_articles)}")


def lambda_test_aws_articles(app_settings, app_logger):
    articles = [
        {
            "article_id": "11111",
            "title": "TSV動作確認用の記事",
            "url": "https://qiita.com/test/items/12345",
            "created_at": "2026-11-05T10:00:00+09:00",
            "summary": "TSVクライアントの動作確認です。",
        },
        {
            "article_id": "22222",
            "title": "TSV動作確認用の記事2",
            "url": "https://qiita.com/test/items/12345",
            "created_at": "2026-11-05T10:00:00+09:00",
            "summary": "TSVクライアントの動作確認です。2",
        },
    ]

    exists_article_method = dynamodb_client.exists_article
    save_article_method = dynamodb_client.save_article
    saved_articles = article_processor.process_articles(
        articles,
        exists_article=exists_article_method,
        save_article=save_article_method,
        app_settings=app_settings,
        app_logger=app_logger,
    )
    app_logger.info(f"保存した件数：{len(saved_articles)}")


def lambda_test_aws_api(app_settings, app_logger):
    articles = qiita_client.fetch_articles(app_settings)
    app_logger.info(f"取得した記事数: {len(articles)}件")
    for article in articles[:3]:
        app_logger.debug(f"記事ID: {article['article_id']}")
        app_logger.debug(f"タイトル: {article['title']}")
        app_logger.debug(f"URL: {article['url']}")
        app_logger.debug(f"投稿日: {article['created_at']}")
        app_logger.debug(f"本文: {article['summary']}")
        app_logger.debug("---")


def lambda_test_aws_bedrock(app_settings, app_logger):
    prompt = """
    以下の記事を、重要な技術的ポイントを残しながら3行で要約してください。

    【記事タイトル】
    Pythonの非同期処理入門：asyncioを使った効率的なプログラム開発

    【記事本文】
    Pythonでは、asyncioモジュールを利用することで非同期処理を実装できます。
    非同期処理は、時間のかかるI/O処理を実行している間に、ほかの処理を進められる仕組みです。

    通常の同期処理では、関数の実行が完了するまで次の処理に進みません。
    例えば、Web APIへのリクエストやファイルの読み込みなど、待ち時間が発生する処理が複数ある場合、
    それぞれの処理が順番に実行されるため、全体の処理時間が長くなることがあります。

    asyncioでは、asyncとawaitを使用して非同期関数を定義します。
    async defで定義した関数はコルーチンとなり、awaitを使用することで、
    非同期処理の完了を待ちながら、イベントループに制御を戻すことができます。

    以下は、asyncioを使用した簡単なサンプルです。

    import asyncio

    async def fetch_data():
        print("データ取得開始")
        await asyncio.sleep(2)
        print("データ取得完了")
        return "取得したデータ"

    async def main():
        result = await fetch_data()
        print(result)

    asyncio.run(main())

    複数の非同期処理を並行して実行する場合は、asyncio.gather()を利用できます。
    これにより、複数のAPIリクエストなどを効率的に実行できます。

    ただし、asyncioは主にI/Oバウンド処理に適しており、
    CPU負荷の高い処理を単純に高速化するものではありません。
    処理内容に応じて、マルチプロセスなどの手法と使い分けることが重要です。
    """

    summary = bedrock_client.invoke_bedrock(prompt, app_settings)
    app_logger.info("Bedrockの生成結果")
    app_logger.info(summary)


def lambda_test_local_aws_slack(app_settings, app_logger):
    message = "Slack投稿の動作確認です。（ローカルとAWS兼用）"

    result = slack_notifier.send_slack_notification(
        message,
        app_settings,
        app_logger,
    )
    if result:
        app_logger.info("Slack通知に成功しました。")
    else:
        app_logger.info("Slack通知に失敗しました。")
