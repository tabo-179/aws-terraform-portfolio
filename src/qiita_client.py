import time

import requests

# TODO: 環境変数に入れておくか？
API_RETRY_WAIT_SECONDS = 5  # APIリトライ時の待機時間（秒）


def validate_article(article: dict) -> None:
    """
    Qiitaの記事データに必須項目が存在するか検証する。

    Args:
        article: Qiita APIから取得した記事データ。

    Returns:
        必須項目がすべて存在する場合はNone。

    Raises:
        ValueError: 必須項目が不足している場合。
    """
    required_fields = [
        "id",
        "title",
        "url",
        "created_at",
        "body",
    ]

    missing_fields = [field for field in required_fields if field not in article]

    if missing_fields:
        raise ValueError(
            f"Qiitaの記事データに必須項目が不足しています: {', '.join(missing_fields)}"
        )


def request_qiita_api(url: str, app_settings: dict) -> list:
    """
    Qiita APIにリクエストを送り、記事データを取得する。

    Args:
        url: リクエスト先URL。
        app_settings: アプリケーション設定。

    Returns:
        APIから取得したJSONデータ。

    Raises:
        requests.exceptions.ConnectionError:
            通信エラーが発生した場合。
        requests.exceptions.HTTPError:
            HTTP 5xxまたは429でリトライし、リトライ回数が上限に達した場合。
        requests.exceptions.RequestException:
            その他のHTTP通信エラーが発生した場合。
    """
    for attempt in range(app_settings["API_MAX_RETRIES"] + 1):
        try:
            response = requests.get(url)
            response.raise_for_status()
            return response.json()

        except requests.exceptions.HTTPError as error:
            status_code = error.response.status_code

            if status_code != 429 and not 500 <= status_code <= 599:
                raise

            if attempt >= app_settings["API_MAX_RETRIES"]:
                raise

            time.sleep(API_RETRY_WAIT_SECONDS)

    raise RuntimeError("Qiita APIのリクエストが終了しませんでした。")


def fetch_articles(app_settings: dict) -> list:
    """
    Qiita APIから記事を取得し、保存用の形式に整形する。

    Args:
        app_settings: アプリケーション設定。

    Returns:
        保存用の形式に整形した記事データのリスト。

    Raises:
        ValueError: 記事データに必須項目が不足している場合。
        requests.exceptions.RequestException: API通信またはHTTPリクエストに失敗した場合。
    """
    formatted_articles = []

    tag = app_settings["TAG_STR"]
    url = f"https://qiita.com/api/v2/tags/{tag}/items"
    articles = request_qiita_api(url, app_settings)

    for article in articles:
        validate_article(article)
        formatted_articles.append(
            {
                "article_id": article["id"],
                "title": article["title"],
                "url": article["url"],
                "created_at": article["created_at"],
                "summary": article["body"],
            }
        )

    return formatted_articles
