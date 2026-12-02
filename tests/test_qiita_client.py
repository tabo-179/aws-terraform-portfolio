import pytest
import requests

import src.qiita_client as qiita_client


def test_validate_article_returns_none_when_required_fields_exist() -> None:
    """必須項目がすべて存在する場合、None（正常終了）を返すこと。"""
    article = {
        "id": "12345",
        "title": "Pythonの記事",
        "url": "https://qiita.com/example",
        "created_at": "2026-12-01T10:00:00+09:00",
        "body": "記事本文",
    }

    result = qiita_client.validate_article(article)

    assert result is None


def test_validate_article_raises_value_error_when_id_is_missing() -> None:
    """記事の必須項目のうち1種類（id）が不足している場合、ValueErrorが発生すること。"""
    article = {
        "title": "Pythonの記事",
        "url": "https://qiita.com/example",
        "created_at": "2026-12-01T10:00:00+09:00",
        "body": "記事本文",
    }

    with pytest.raises(ValueError, match="id"):
        qiita_client.validate_article(article)


def test_validate_article_raises_value_error_when_multiple_fields_are_missing() -> None:
    """記事の必須項目のうち複数項目が不足している場合、ValueErrorが発生し不足項目が通知されること。"""
    article = {
        "title": "Pythonの記事",
    }

    with pytest.raises(ValueError, match="id.*url.*created_at.*body"):
        qiita_client.validate_article(article)


def test_request_qiita_api_returns_json_when_request_succeeds(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """APIリクエストが成功した場合、レスポンスのJSONを返すこと。"""
    expected_data = [
        {
            "id": "article-001",
            "title": "Pythonの記事",
            "url": "https://qiita.com/example/items/article-001",
            "created_at": "2026-12-01T10:00:00+09:00",
            "body": "記事本文",
        }
    ]

    class MockResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return expected_data

    def mock_get(url):
        return MockResponse()

    monkeypatch.setattr(qiita_client.requests, "get", mock_get)

    app_settings = {
        "API_MAX_RETRIES": 3,
    }

    result = qiita_client.request_qiita_api(
        "https://qiita.com/api/v2/tags/python/items",
        app_settings,
    )

    assert result == expected_data


def test_request_qiita_api_raises_connection_error_when_request_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """通信エラーが発生した場合、ConnectionErrorが伝播すること。"""
    app_settings = {
        "API_MAX_RETRIES": 3,
    }

    def mock_get(url):
        raise requests.exceptions.ConnectionError("通信エラー")

    monkeypatch.setattr(qiita_client.requests, "get", mock_get)

    with pytest.raises(requests.exceptions.ConnectionError):
        qiita_client.request_qiita_api("https://qiita.com/api/v2/tags/python/items", app_settings)


def test_request_qiita_api_retries_when_server_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """HTTP 5xxが発生した場合、設定された回数までリトライすること。"""
    app_settings = {
        "API_MAX_RETRIES": 3,
    }
    call_count = 0
    sleep_times = []
    expected_data = [{"id": "article-001"}]

    class MockResponse:
        def __init__(self, status_code, data=None):
            self.status_code = status_code
            self.data = data

        def raise_for_status(self):
            if self.status_code >= 500:
                error = requests.exceptions.HTTPError(f"HTTPエラー: {self.status_code}")
                error.response = self
                raise error

        def json(self):
            return self.data

    def mock_get(url):
        nonlocal call_count
        call_count += 1

        if call_count <= app_settings["API_MAX_RETRIES"]:
            return MockResponse(500)

        return MockResponse(200, expected_data)

    def mock_sleep(seconds):
        sleep_times.append(seconds)

    monkeypatch.setattr(qiita_client.requests, "get", mock_get)
    monkeypatch.setattr(qiita_client.time, "sleep", mock_sleep)

    result = qiita_client.request_qiita_api(
        "https://qiita.com/api/v2/tags/python/items",
        app_settings,
    )

    assert result == expected_data
    assert call_count == app_settings["API_MAX_RETRIES"] + 1
    assert sleep_times == [qiita_client.API_RETRY_WAIT_SECONDS] * app_settings["API_MAX_RETRIES"]


def test_request_qiita_api_retries_when_rate_limited(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """HTTP 429が発生した場合、リトライすること。"""
    app_settings = {
        "API_MAX_RETRIES": 3,
    }
    call_count = 0
    expected_data = [{"id": "article-001"}]

    class MockResponse:
        def __init__(self, status_code, data=None):
            self.status_code = status_code
            self.data = data

        def raise_for_status(self):
            if self.status_code == 429:
                error = requests.exceptions.HTTPError(f"HTTPエラー: {self.status_code}")
                error.response = self
                raise error

        def json(self):
            return self.data

    def mock_get(url):
        nonlocal call_count
        call_count += 1

        if call_count <= app_settings["API_MAX_RETRIES"]:
            return MockResponse(429)

        return MockResponse(200, expected_data)

    sleep_times = []

    def mock_sleep(seconds):
        sleep_times.append(seconds)

    monkeypatch.setattr(qiita_client.requests, "get", mock_get)
    monkeypatch.setattr(qiita_client.time, "sleep", mock_sleep)

    result = qiita_client.request_qiita_api(
        "https://qiita.com/api/v2/tags/python/items",
        app_settings,
    )

    assert result == expected_data
    assert call_count == app_settings["API_MAX_RETRIES"] + 1
    assert sleep_times == [qiita_client.API_RETRY_WAIT_SECONDS] * app_settings["API_MAX_RETRIES"]


def test_request_qiita_api_raises_http_error_when_retry_limit_is_reached(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """リトライ上限に達した場合、HTTPErrorが発生すること。"""
    app_settings = {
        "API_MAX_RETRIES": 3,
    }
    call_count = 0

    class MockResponse:
        def __init__(self):
            self.status_code = 500

        def raise_for_status(self):
            error = requests.exceptions.HTTPError("HTTPエラー: 500")
            error.response = self
            raise error

    def mock_get(url):
        nonlocal call_count
        call_count += 1
        return MockResponse()

    sleep_times = []

    def mock_sleep(seconds):
        sleep_times.append(seconds)

    monkeypatch.setattr(qiita_client.requests, "get", mock_get)
    monkeypatch.setattr(qiita_client.time, "sleep", mock_sleep)

    with pytest.raises(requests.exceptions.HTTPError):
        qiita_client.request_qiita_api(
            "https://qiita.com/api/v2/tags/python/items",
            app_settings,
        )

    assert call_count == app_settings["API_MAX_RETRIES"] + 1
    assert sleep_times == [qiita_client.API_RETRY_WAIT_SECONDS] * app_settings["API_MAX_RETRIES"]


def test_fetch_articles_returns_formatted_articles(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """APIから取得した記事を保存用の項目名に整形して返すこと。"""
    app_settings = {
        "TAG_STR": "python",
    }
    articles = [
        {
            "id": "article-001",
            "title": "Pythonの記事",
            "url": "https://qiita.com/example/items/article-001",
            "created_at": "2026-12-01T10:00:00+09:00",
            "body": "記事本文",
        }
    ]

    def mock_request_qiita_api(url: str, app_settings: dict) -> list:
        return articles

    monkeypatch.setattr(
        qiita_client,
        "request_qiita_api",
        mock_request_qiita_api,
    )

    result = qiita_client.fetch_articles(app_settings)

    assert result == [
        {
            "article_id": "article-001",
            "title": "Pythonの記事",
            "url": "https://qiita.com/example/items/article-001",
            "created_at": "2026-12-01T10:00:00+09:00",
            "summary": "記事本文",
        }
    ]


def test_fetch_articles_returns_empty_list_when_no_articles(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """APIの取得結果が空の場合、空リストを返すこと。"""
    app_settings = {
        "TAG_STR": "python",
    }

    def mock_request_qiita_api(url: str, app_settings: dict) -> list:
        return []

    monkeypatch.setattr(
        qiita_client,
        "request_qiita_api",
        mock_request_qiita_api,
    )

    result = qiita_client.fetch_articles(app_settings)

    assert result == []


def test_fetch_articles_raises_value_error_when_required_field_is_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """記事の必須項目が不足している場合、ValueErrorが発生すること。"""
    app_settings = {
        "TAG_STR": "python",
    }
    articles = [
        {
            "id": "article-001",
            "title": "Pythonの記事",
            "url": "https://qiita.com/example/items/article-001",
            "created_at": "2026-12-01T10:00:00+09:00",
            # bodyを意図的に省略
        }
    ]

    def mock_request_qiita_api(url: str, app_settings: dict) -> list:
        return articles

    monkeypatch.setattr(
        qiita_client,
        "request_qiita_api",
        mock_request_qiita_api,
    )

    with pytest.raises(ValueError, match="body"):
        qiita_client.fetch_articles(app_settings)


def test_fetch_articles_raises_connection_error_when_api_request_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """API通信エラーが発生した場合、ConnectionErrorが伝播すること。"""
    app_settings = {
        "TAG_STR": "python",
    }

    def mock_request_qiita_api(url: str, app_settings: dict) -> list:
        raise requests.exceptions.ConnectionError("通信エラー")

    monkeypatch.setattr(
        qiita_client,
        "request_qiita_api",
        mock_request_qiita_api,
    )

    with pytest.raises(requests.exceptions.ConnectionError):
        qiita_client.fetch_articles(app_settings)
