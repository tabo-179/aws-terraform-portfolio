import logging

import pytest
import requests

import src.slack_notifier as slack_notifier


def test_request_slack_webhook_returns_true_when_post_succeeds(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Slackへの投稿が成功した場合、Trueを返すこと。"""
    app_settings = {
        "SLACK_WEBHOOK_URL": "https://hooks.slack.com/services/test",
        "SLACK_TIMEOUT": 10,
    }
    message = "Slack通知のテストです。"
    call_args = {}

    class MockResponse:
        text = "ok"

        def raise_for_status(self) -> None:
            pass

    def mock_post(url: str, json: dict, timeout: int) -> MockResponse:
        call_args["url"] = url
        call_args["json"] = json
        call_args["timeout"] = timeout
        return MockResponse()

    monkeypatch.setattr(slack_notifier.requests, "post", mock_post)

    result = slack_notifier.request_slack_webhook(message, app_settings)

    assert result is True
    assert call_args == {
        "url": app_settings["SLACK_WEBHOOK_URL"],
        "json": {"text": message},
        "timeout": app_settings["SLACK_TIMEOUT"],
    }


def test_request_slack_webhook_raises_http_error_when_post_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """HTTPエラーが発生した場合、HTTPErrorが伝播すること。"""
    app_settings = {
        "SLACK_WEBHOOK_URL": "https://hooks.slack.com/services/test",
        "SLACK_TIMEOUT": 10,
    }

    def mock_post(url: str, json: dict, timeout: int):
        response = requests.Response()
        response.status_code = 500
        raise_error = requests.exceptions.HTTPError("HTTPエラー")
        raise_error.response = response
        return MockResponse(response, raise_error)

    class MockResponse:
        def __init__(self, response, error):
            self.response = response
            self.error = error

        def raise_for_status(self) -> None:
            raise self.error

    monkeypatch.setattr(slack_notifier.requests, "post", mock_post)

    with pytest.raises(requests.exceptions.HTTPError):
        slack_notifier.request_slack_webhook(
            "Slack通知のテストです。",
            app_settings,
        )


def test_request_slack_webhook_raises_value_error_on_invalid_response(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Slackから正常応答以外が返された場合、ValueErrorが発生すること。"""
    app_settings = {
        "SLACK_WEBHOOK_URL": "https://hooks.slack.com/services/test",
        "SLACK_TIMEOUT": 10,
    }

    class MockResponse:
        text = "invalid_payload"

        def raise_for_status(self) -> None:
            pass

    def mock_post(url: str, json: dict, timeout: int) -> MockResponse:
        return MockResponse()

    monkeypatch.setattr(slack_notifier.requests, "post", mock_post)

    with pytest.raises(ValueError, match="Slackへの投稿に失敗しました"):
        slack_notifier.request_slack_webhook(
            "Slack通知のテストです。",
            app_settings,
        )


def test_send_slack_notification_returns_true_when_post_succeeds(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Slackへの投稿が成功した場合、Trueを返すこと。"""
    app_settings = {
        "SLACK_MAX_RETRIES": 3,
        "SLACK_RETRY_INTERVAL": 5,
    }
    app_logger = logging.getLogger("test_slack_notifier")

    def mock_request_slack_webhook(
        message: str,
        app_settings: dict,
    ) -> bool:
        return True

    monkeypatch.setattr(
        slack_notifier,
        "request_slack_webhook",
        mock_request_slack_webhook,
    )

    result = slack_notifier.send_slack_notification(
        "Slack通知のテストです。",
        app_settings,
        app_logger,
    )

    assert result is True


def test_send_slack_notification_retries_and_succeeds(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """初回投稿に失敗しても、リトライ後に成功すればTrueを返すこと。"""
    app_settings = {
        "SLACK_MAX_RETRIES": 3,
        "SLACK_RETRY_INTERVAL": 5,
    }
    app_logger = logging.getLogger("test_slack_notifier")
    call_count = 0
    sleep_times = []

    def mock_request_slack_webhook(
        message: str,
        app_settings: dict,
    ) -> bool:
        nonlocal call_count
        call_count += 1

        if call_count == 1:
            raise requests.exceptions.ConnectionError("通信エラー")

        return True

    def mock_sleep(seconds: int) -> None:
        sleep_times.append(seconds)

    monkeypatch.setattr(
        slack_notifier,
        "request_slack_webhook",
        mock_request_slack_webhook,
    )
    monkeypatch.setattr(slack_notifier.time, "sleep", mock_sleep)

    result = slack_notifier.send_slack_notification(
        "Slack通知のテストです。",
        app_settings,
        app_logger,
    )

    assert result is True
    assert call_count == 2
    assert sleep_times == [app_settings["SLACK_RETRY_INTERVAL"]]


def test_send_slack_notification_returns_false_when_retry_limit_is_reached(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """リトライ上限に達しても投稿に失敗した場合、Falseを返すこと。"""
    app_settings = {
        "SLACK_MAX_RETRIES": 3,
        "SLACK_RETRY_INTERVAL": 5,
    }
    app_logger = logging.getLogger("test_slack_notifier")
    call_count = 0
    sleep_times = []

    def mock_request_slack_webhook(
        message: str,
        app_settings: dict,
    ) -> bool:
        nonlocal call_count
        call_count += 1
        raise requests.exceptions.ConnectionError("通信エラー")

    def mock_sleep(seconds: int) -> None:
        sleep_times.append(seconds)

    monkeypatch.setattr(
        slack_notifier,
        "request_slack_webhook",
        mock_request_slack_webhook,
    )
    monkeypatch.setattr(slack_notifier.time, "sleep", mock_sleep)

    result = slack_notifier.send_slack_notification(
        "Slack通知のテストです。",
        app_settings,
        app_logger,
    )

    assert result is False
    assert call_count == app_settings["SLACK_MAX_RETRIES"] + 1
    assert sleep_times == [app_settings["SLACK_RETRY_INTERVAL"]] * app_settings["SLACK_MAX_RETRIES"]


# TODO: app_logger.error() がエラー内容を正しく出力することを検証するテストを追加する。
