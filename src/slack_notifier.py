import logging
import time

import requests


def request_slack_webhook(message: str, app_settings: dict) -> bool:
    """
    Slack Webhookにメッセージを送信する。

    Args:
        message: Slackに投稿するメッセージ。
        app_settings: アプリケーション設定。

    Returns:
        投稿に成功した場合はTrue。

    Raises:
        requests.exceptions.RequestException:
            投稿に失敗（HTTP通信またはHTTPステータスエラー）が発生した場合。
    """
    response = requests.post(
        app_settings["SLACK_WEBHOOK_URL"],
        json={"text": message},
        timeout=app_settings["SLACK_TIMEOUT"],
    )

    response.raise_for_status()

    if response.text != "ok":
        raise ValueError(f"Slackへの投稿に失敗しました: {response.text}")

    return True


def send_slack_notification(message: str, app_settings: dict, app_logger: logging.Logger) -> bool:
    """
    Slackへの通知を送信し、失敗時は指定回数までリトライする。

    Args:
        message: Slackに投稿するメッセージ。
        app_settings: アプリケーション設定。

    Returns:
        投稿に成功した場合はTrue、リトライ上限に達した場合はFalse。

    Raises:
        KeyError: 必要な設定値が存在しない場合。
    """
    max_retries = app_settings["SLACK_MAX_RETRIES"]
    retry_interval = app_settings["SLACK_RETRY_INTERVAL"]

    for attempt in range(max_retries + 1):
        try:
            return request_slack_webhook(message, app_settings)
        except (
            requests.exceptions.RequestException,
            ValueError,
        ) as error:
            app_logger.error(f"Slackへの通知に失敗しました: {error}")

            if attempt == max_retries:
                # TODO: SSMを利用したメール通知を実装する。
                return False

            time.sleep(retry_interval)

    return False
