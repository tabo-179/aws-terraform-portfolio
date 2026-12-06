import logging
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import pytest

import src.storage.article_processor as article_processor
import src.summarizer as summarizer


def test_calculate_ttl_returns_timestamp_with_days() -> None:
    """指定した「N日後」のUnixタイムスタンプを返す。"""
    base_time: datetime = datetime(2026, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
    days: int = 30

    with patch("src.storage.article_processor.datetime") as mock_datetime:
        mock_datetime.now.return_value = base_time

        result: int = article_processor.calculate_ttl(days=days)

    expected: int = int((base_time + timedelta(days=days)).timestamp())

    assert result == expected


def test_calculate_ttl_returns_timestamp_with_hours() -> None:
    """指定した「N時間後」のUnixタイムスタンプを返す。"""
    base_time: datetime = datetime(2026, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
    hours: int = 12

    with patch("src.storage.article_processor.datetime") as mock_datetime:
        mock_datetime.now.return_value = base_time

        result: int = article_processor.calculate_ttl(hours=hours)

    expected: int = int((base_time + timedelta(hours=hours)).timestamp())

    assert result == expected


def test_calculate_ttl_returns_timestamp_with_minutes() -> None:
    """指定した「N分後」のUnixタイムスタンプを返す。"""
    base_time: datetime = datetime(2026, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
    minutes: int = 30

    with patch("src.storage.article_processor.datetime") as mock_datetime:
        mock_datetime.now.return_value = base_time

        result: int = article_processor.calculate_ttl(minutes=minutes)

    expected: int = int((base_time + timedelta(minutes=minutes)).timestamp())

    assert result == expected


def test_calculate_ttl_returns_timestamp_with_combined_values() -> None:
    """日数・時間・分を組み合わせたUnixタイムスタンプを返す。"""
    base_time: datetime = datetime(2026, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
    days: int = 2
    hours: int = 12
    minutes: int = 30

    with patch("src.storage.article_processor.datetime") as mock_datetime:
        mock_datetime.now.return_value = base_time

        result: int = article_processor.calculate_ttl(
            days=days,
            hours=hours,
            minutes=minutes,
        )

    expected: int = int(
        (base_time + timedelta(days=days, hours=hours, minutes=minutes)).timestamp()
    )

    assert result == expected


def test_calculate_ttl_returns_current_timestamp_when_all_values_are_zero() -> None:
    """日数・時間・分数がすべて0の場合、現在のUnixタイムスタンプを返す。"""
    base_time: datetime = datetime(2026, 1, 1, 0, 0, 0, tzinfo=timezone.utc)

    with patch("src.storage.article_processor.datetime") as mock_datetime:
        mock_datetime.now.return_value = base_time

        result: int = article_processor.calculate_ttl()

    expected: int = int(base_time.timestamp())

    assert result == expected


def test_validate_article_returns_true_when_article_id_exists() -> None:
    """記事IDが存在する場合、Trueを返すことを確認する。"""
    article: dict[str, str] = {
        "article_id": "12345",
    }

    result: bool = article_processor.validate_article(article)

    assert result is True


def test_validate_article_returns_false_when_article_id_is_missing() -> None:
    """記事IDがない場合、Falseを返すことを確認する。"""
    article: dict[str, str] = {}

    result: bool = article_processor.validate_article(article)

    assert result is False


def test_validate_article_returns_false_when_article_id_is_empty() -> None:
    """記事IDが空文字の場合、Falseを返すことを確認する。"""
    article: dict[str, str] = {
        "article_id": "",
    }

    result: bool = article_processor.validate_article(article)

    assert result is False


def test_process_articles_saves_valid_article(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """未保存の記事を1件処理し、保存されることを確認する。"""
    article: dict[str, str] = {
        "article_id": "12345",
        "title": "Pythonのテスト記事",
        "url": "https://qiita.com/example/items/12345",
        "created_at": "2026-11-05T10:00:00+09:00",
    }
    articles: list[dict[str, str]] = [article]

    saved_articles: list[dict[str, str]] = []
    app_logger: logging.Logger = logging.getLogger(__name__)

    def dummy_exists_article(
        article_id: str,
        app_settings: dict,
    ) -> bool:
        """記事が存在しないことを返す。"""
        return False

    def dummy_save_article(
        article: dict[str, str],
        app_settings: dict,
    ) -> bool:
        """保存対象の記事を記録し、保存成功を返す。"""
        saved_articles.append(article)
        return True

    def dummy_summarize_article(
        article: dict[str, str],
        app_settings: dict,
        app_logger: logging.Logger,
    ) -> str:
        """固定の要約結果を返す。"""
        return "要約結果"

    monkeypatch.setattr(
        article_processor.summarizer,
        "summarize_article",
        dummy_summarize_article,
    )

    app_settings: dict = {
        "DYNAMODB_TTL_DAYS": 30,
        "MAX_ARTICLES_TO_POST": 3,
    }

    result_articles: list[dict[str, str]]
    result_articles = article_processor.process_articles(
        articles,
        dummy_exists_article,
        dummy_save_article,
        app_settings,
        app_logger,
    )

    assert len(result_articles) == 1
    assert result_articles[0]["article_id"] == "12345"
    assert result_articles[0]["summary"] == "要約結果"
    assert "expires_at" in result_articles[0]
    assert result_articles[0]["expires_at"].isdigit()


def test_process_articles_skips_existing_article(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """既に保存済みの記事はスキップ（要約も保存もせず、通知対象からも除外）する。"""
    article: dict[str, str] = {
        "article_id": "12345",
        "title": "Pythonのテスト記事",
        "url": "https://qiita.com/example/items/12345",
        "created_at": "2026-11-05T10:00:00+09:00",
        "summary": "元の記事本文",
    }
    articles: list[dict[str, str]] = [article]
    app_logger: logging.Logger = logging.getLogger(__name__)

    def dummy_exists_article(
        article_id: str,
        app_settings: dict,
    ) -> bool:
        """記事が既に存在することを返す。"""
        return True

    def dummy_save_article(
        article: dict[str, str],
        app_settings: dict,
    ) -> bool:
        pytest.fail("保存済みの記事は保存処理を呼び出してはいけません。")

    def dummy_summarize_article(
        article: dict[str, str],
        app_settings: dict,
        app_logger: logging.Logger,
    ) -> str:
        pytest.fail("保存済みの記事は要約処理を呼び出してはいけません。")

    monkeypatch.setattr(
        article_processor.summarizer,
        "summarize_article",
        dummy_summarize_article,
    )

    app_settings: dict = {
        "DYNAMODB_TTL_DAYS": 30,
        "MAX_ARTICLES_TO_POST": 3,
    }

    # caplog（pytest標準）：テスト中にログを取得し、指定のログレベル以上のログを記録するための仕組み
    with caplog.at_level(logging.DEBUG):
        result_articles: list[dict[str, str]]
        result_articles = article_processor.process_articles(
            articles,
            dummy_exists_article,
            dummy_save_article,
            app_settings,
            app_logger,
        )

    assert len(result_articles) == 0
    assert result_articles == []
    assert "既に保存済みの記事" in caplog.text


def test_process_articles_skips_invalid_article() -> None:
    """article_idが存在しない不正な記事はスキップされることを確認する。"""
    article: dict[str, str] = {
        "title": "Pythonのテスト記事",
        "url": "https://qiita.com/example/items/12345",
        "created_at": "2026-11-05T10:00:00+09:00",
    }
    articles: list[dict[str, str]] = [article]

    def dummy_exists_article(article_id: str, app_settings: dict) -> bool:
        """記事が存在しないことを返す。"""
        return False

    def dummy_save_article(article: dict[str, str], app_settings: dict) -> bool:
        pytest.fail("不正な記事は保存処理を呼び出してはいけません。")

    app_settings: dict = {
        "DYNAMODB_TTL_DAYS": 30,
        "MAX_ARTICLES_TO_POST": 3,
    }
    app_logger: logging.Logger = logging.getLogger(__name__)

    result_articles: list[dict[str, str]]
    result_articles = article_processor.process_articles(
        articles,
        dummy_exists_article,
        dummy_save_article,
        app_settings,
        app_logger,
    )

    assert len(result_articles) == 0
    assert result_articles == []


def test_process_articles_continues_when_article_is_invalid(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """不正な記事があればスキップし、次の処理を継続することを確認する。"""
    invalid_article: dict[str, str] = {
        "title": "不正な記事",
        "url": "https://qiita.com/example/items/invalid",
        "created_at": "2026-11-05T10:00:00+09:00",
    }
    valid_article: dict[str, str] = {
        "article_id": "12345",
        "title": "Pythonのテスト記事",
        "url": "https://qiita.com/example/items/12345",
        "created_at": "2026-11-05T10:00:00+09:00",
    }
    articles: list[dict[str, str]] = [invalid_article, valid_article]

    saved_articles: list[dict[str, str]] = []

    app_logger: logging.Logger = logging.getLogger(__name__)

    def dummy_exists_article(article_id: str, app_settings: dict) -> bool:
        """記事が存在しないことを返す。"""
        return False

    def dummy_save_article(article: dict[str, str], app_settings: dict) -> bool:
        """保存対象の記事を記録し、保存成功を返す。"""
        saved_articles.append(article.copy())
        return True

    def dummy_summarize_article(
        article: dict[str, str],
        app_settings: dict,
        app_logger: logging.Logger,
    ) -> str:
        """固定の要約結果を返す。"""
        return "要約結果"

    monkeypatch.setattr(
        article_processor.summarizer,
        "summarize_article",
        dummy_summarize_article,
    )

    app_settings: dict = {
        "DYNAMODB_TTL_DAYS": 30,
        "MAX_ARTICLES_TO_POST": 3,
    }

    result_articles: list[dict[str, str]]
    result_articles = article_processor.process_articles(
        articles,
        dummy_exists_article,
        dummy_save_article,
        app_settings,
        app_logger,
    )

    assert len(result_articles) == 1
    assert result_articles[0]["article_id"] == "12345"
    assert result_articles[0]["summary"] == "要約結果"


def test_process_articles_continues_when_summarization_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """要約の生成に失敗しても、次の記事の処理を続けることを確認する。"""
    articles: list[dict[str, str]] = [
        {
            "article_id": "11111",
            "title": "要約に失敗する記事",
            "url": "https://qiita.com/example/items/11111",
            "created_at": "2026-11-05T10:00:00+09:00",
        },
        {
            "article_id": "22222",
            "title": "正常に処理される記事",
            "url": "https://qiita.com/example/items/22222",
            "created_at": "2026-11-05T10:00:00+09:00",
        },
    ]
    summarization_error = summarizer.MSG_SUMMARY_GENERATION_FAILED.format(article_id="11111")
    app_logger: logging.Logger = logging.getLogger(__name__)

    def dummy_exists_article(article_id: str, app_settings: dict) -> bool:
        """記事が存在しないことを返す。"""
        return False

    def dummy_summarize_article(
        article: dict[str, str],
        app_settings: dict,
        app_logger: logging.Logger,
    ) -> str:
        """1件目の要約では失敗、2件目は要約に成功した"""
        if article["article_id"] == "11111":
            return summarization_error

        return "要約結果"

    monkeypatch.setattr(
        article_processor.summarizer,
        "summarize_article",
        dummy_summarize_article,
    )

    def dummy_save_article(article: dict[str, str], app_settings: dict) -> bool:
        """保存対象の記事を記録し、保存成功を返す。"""
        return True

    app_settings: dict = {
        "DYNAMODB_TTL_DAYS": 30,
        "MAX_ARTICLES_TO_POST": 3,
    }

    result_articles: list[dict[str, str]]
    result_articles = article_processor.process_articles(
        articles,
        dummy_exists_article,
        dummy_save_article,
        app_settings,
        app_logger,
    )

    assert len(result_articles) == 2
    assert result_articles[0]["summary"] == summarization_error
    assert result_articles[1]["summary"] == "要約結果"


def test_process_articles_continues_when_saving_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """1件目の保存に失敗しても、次の記事の処理を続けることを確認する。"""
    articles: list[dict[str, str]] = [
        {
            "article_id": "12345",
            "title": "保存に失敗する記事",
            "url": "https://qiita.com/example/items/12345",
            "created_at": "2026-11-05T10:00:00+09:00",
        },
        {
            "article_id": "67890",
            "title": "正常に保存される記事",
            "url": "https://qiita.com/example/items/67890",
            "created_at": "2026-11-05T10:00:00+09:00",
        },
    ]
    saved_articles: list[dict[str, str]] = []
    app_logger: logging.Logger = logging.getLogger(__name__)

    def dummy_exists_article(article_id: str, app_settings: dict) -> bool:
        """記事が存在しないことを返す。"""
        return False

    def dummy_save_article(article: dict[str, str], app_settings: dict) -> bool:
        """1件目の保存で例外を発生させ、2件目は保存成功を返す。"""
        if article["article_id"] == "12345":
            raise ValueError("保存に失敗しました。")

        saved_articles.append(article.copy())
        return True

    def dummy_summarize_article(
        article: dict[str, str],
        app_settings: dict,
        app_logger: logging.Logger,
    ) -> str:
        """固定の要約結果を返す。"""
        return "要約結果"

    monkeypatch.setattr(
        article_processor.summarizer,
        "summarize_article",
        dummy_summarize_article,
    )

    app_settings: dict = {
        "DYNAMODB_TTL_DAYS": 30,
        "MAX_ARTICLES_TO_POST": 3,
    }

    result_articles: list[dict[str, str]]
    result_articles = article_processor.process_articles(
        articles,
        dummy_exists_article,
        dummy_save_article,
        app_settings,
        app_logger,
    )

    assert len(result_articles) == 1
    assert result_articles[0]["article_id"] == "67890"
    assert result_articles[0]["summary"] == "要約結果"


def test_process_articles_calculates_ttl(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """設定された保持日数でTTLが計算されることを確認する。"""
    base_time: datetime = datetime(2026, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
    days: int = 30

    article: dict[str, str] = {
        "article_id": "12345",
        "title": "Pythonのテスト記事",
        "url": "https://qiita.com/example/items/12345",
        "created_at": "2026-01-01T09:00:00+09:00",
    }
    articles: list[dict[str, str]] = [article]
    saved_articles: list[dict[str, str]] = []
    app_logger: logging.Logger = logging.getLogger(__name__)

    def dummy_exists_article(article_id: str, app_settings: dict) -> bool:
        """記事が存在しないことを返す。"""
        return False

    def dummy_save_article(article: dict[str, str], app_settings: dict) -> bool:
        """保存対象の記事を記録し、保存成功を返す。"""
        saved_articles.append(article.copy())
        return True

    def dummy_summarize_article(
        article: dict[str, str],
        app_settings: dict,
        app_logger: logging.Logger,
    ) -> str:
        """固定の要約結果を返す。"""
        return "要約結果"

    monkeypatch.setattr(
        article_processor.summarizer,
        "summarize_article",
        dummy_summarize_article,
    )

    app_settings: dict = {
        "DYNAMODB_TTL_DAYS": days,
        "MAX_ARTICLES_TO_POST": 3,
    }

    with patch("src.storage.article_processor.datetime") as mock_datetime:
        mock_datetime.now.return_value = base_time

        result_articles: list[dict[str, str]]
        result_articles = article_processor.process_articles(
            articles,
            dummy_exists_article,
            dummy_save_article,
            app_settings,
            app_logger,
        )

    expected_ttl: int = int((base_time + timedelta(days=days)).timestamp())

    assert len(result_articles) == 1
    assert result_articles[0]["expires_at"] == str(expected_ttl)


def test_process_articles_stops_at_requested_article_count(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """指定の保存件数に達したら記事の処理を終了することを確認する。"""
    articles: list[dict[str, str]] = [
        {
            "article_id": "12345",
            "title": "1件目の記事",
            "url": "https://qiita.com/example/items/12345",
        },
        {
            "article_id": "67890",
            "title": "2件目の記事",
            "url": "https://qiita.com/example/items/67890",
        },
        {
            "article_id": "33333",
            "title": "3件目の記事",
            "url": "https://qiita.com/example/items/33333",
        },
    ]
    saved_articles: list[dict[str, str]] = []
    app_logger: logging.Logger = logging.getLogger(__name__)

    def dummy_exists_article(article_id: str, app_settings: dict) -> bool:
        """記事が存在しないことを返す。"""
        return False

    def dummy_save_article(article: dict[str, str], app_settings: dict) -> bool:
        """保存対象の記事を記録し、保存成功を返す。"""
        saved_articles.append(article.copy())
        return True

    def dummy_summarize_article(
        article: dict[str, str],
        app_settings: dict,
        app_logger: logging.Logger,
    ) -> str:
        """固定の要約結果を返す。"""
        return "要約結果"

    monkeypatch.setattr(
        article_processor.summarizer,
        "summarize_article",
        dummy_summarize_article,
    )

    app_settings: dict = {
        "DYNAMODB_TTL_DAYS": 30,
        "MAX_ARTICLES_TO_POST": 2,
    }

    result_articles: list[dict[str, str]]
    result_articles = article_processor.process_articles(
        articles,
        dummy_exists_article,
        dummy_save_article,
        app_settings,
        app_logger,
    )

    assert len(result_articles) == 2
    assert [article["article_id"] for article in result_articles] == [
        "12345",
        "67890",
    ]


def test_process_articles_returns_saved_article_count(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """保存に成功した記事数と記事一覧を返すことを確認する。"""
    articles: list[dict[str, str]] = [
        {
            "article_id": "11111",
            "title": "1件目の記事",
            "url": "https://qiita.com/example/items/11111",
        },
        {
            "article_id": "22222",
            "title": "2件目の記事",
            "url": "https://qiita.com/example/items/22222",
        },
        {
            "article_id": "33333",
            "title": "3件目の記事",
            "url": "https://qiita.com/example/items/33333",
        },
    ]
    saved_articles: list[dict[str, str]] = []
    app_logger: logging.Logger = logging.getLogger(__name__)

    def dummy_exists_article(article_id: str, app_settings: dict) -> bool:
        """記事が存在しないことを返す。"""
        return False

    def dummy_save_article(article: dict[str, str], app_settings: dict) -> bool:
        """2件目まで保存成功を返し、3件目の保存で例外を発生させる。"""
        if article["article_id"] == "33333":
            raise ValueError("保存に失敗しました。")

        saved_articles.append(article.copy())
        return True

    def dummy_summarize_article(
        article: dict[str, str],
        app_settings: dict,
        app_logger: logging.Logger,
    ) -> str:
        """固定の要約結果を返す。"""
        return "要約結果"

    monkeypatch.setattr(
        article_processor.summarizer,
        "summarize_article",
        dummy_summarize_article,
    )

    app_settings: dict = {
        "DYNAMODB_TTL_DAYS": 30,
        "MAX_ARTICLES_TO_POST": 10,
    }

    result_articles: list[dict[str, str]]
    result_articles = article_processor.process_articles(
        articles,
        dummy_exists_article,
        dummy_save_article,
        app_settings,
        app_logger,
    )

    assert len(result_articles) == 2
    assert [article["article_id"] for article in result_articles] == [
        "11111",
        "22222",
    ]


def test_process_articles_returns_only_saved_articles(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """保存済み・不正・保存失敗の記事を除き、保存成功記事だけを返す。"""
    articles: list[dict[str, str]] = [
        {
            "article_id": "11111",
            "title": "保存済みの記事",
            "summary": "元の記事本文",
        },
        {
            "title": "不正な記事",
        },
        {
            "article_id": "22222",
            "title": "保存に失敗する記事",
        },
        {
            "article_id": "33333",
            "title": "保存に成功する記事",
        },
    ]

    app_logger: logging.Logger = logging.getLogger(__name__)

    def dummy_exists_article(article_id: str, app_settings: dict) -> bool:
        return article_id == "11111"

    def dummy_save_article(article: dict[str, str], app_settings: dict) -> bool:
        if article["article_id"] == "22222":
            raise ValueError("保存に失敗しました。")
        return True

    def dummy_summarize_article(
        article: dict[str, str],
        app_settings: dict,
        app_logger: logging.Logger,
    ) -> str:
        return "要約結果"

    monkeypatch.setattr(
        article_processor.summarizer,
        "summarize_article",
        dummy_summarize_article,
    )

    app_settings: dict = {
        "DYNAMODB_TTL_DAYS": 30,
        "MAX_ARTICLES_TO_POST": 10,
    }

    result_articles: list[dict[str, str]]
    result_articles = article_processor.process_articles(
        articles,
        dummy_exists_article,
        dummy_save_article,
        app_settings,
        app_logger,
    )

    assert len(result_articles) == 1
    assert result_articles[0]["article_id"] == "33333"
    assert result_articles[0]["summary"] == "要約結果"
