import logging
import sys
from pathlib import Path

import pytest
from botocore.exceptions import BotoCoreError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import summarizer

# TODO:追加を検討
# test_summarize_article_includes_article_id_in_failure_message
# 固定文言に記事IDが含まれることを確認する


def test_summarize_article_returns_failure_message_when_summary_disabled() -> None:
    """要約OFFの場合、固定文言を返すこと。"""

    article = {
        "article_id": "test-001",
        "title": "Python入門",
        "summary": "記事本文",
    }
    app_settings = {
        "SUMMARY_ENABLED": False,
    }
    app_logger = logging.getLogger(__name__)

    result = summarizer.summarize_article(
        article,
        app_settings,
        app_logger,
    )

    expected = summarizer.MSG_SUMMARY_DISABLED
    assert result == expected


def test_summarize_article_does_not_call_bedrock_when_summary_disabled(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """要約OFFの場合、Bedrockを呼び出さないこと。"""

    article = {
        "article_id": "test-001",
        "title": "Python入門",
        "summary": "記事本文",
    }
    app_settings = {
        "SUMMARY_ENABLED": False,
    }
    app_logger = logging.getLogger(__name__)

    def mock_invoke_bedrock(*args, **kwargs):
        pytest.fail("要約OFFの場合、Bedrockを呼び出してはいけません。")

    monkeypatch.setattr(
        summarizer.bedrock_client,
        "invoke_bedrock",
        mock_invoke_bedrock,
    )

    summarizer.summarize_article(
        article,
        app_settings,
        app_logger,
    )


def test_summarize_article_returns_summary(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Bedrockの生成結果を返すこと。"""

    article = {
        "article_id": "test-001",
        "title": "Python入門",
        "summary": "記事本文",
    }
    app_settings = {
        "SUMMARY_ENABLED": True,
    }
    app_logger = logging.getLogger(__name__)

    expected = "- 要約1\n- 要約2\n- 要約3"

    monkeypatch.setattr(
        summarizer.bedrock_client,
        "invoke_bedrock",
        lambda prompt, settings: expected,
    )

    result = summarizer.summarize_article(
        article,
        app_settings,
        app_logger,
    )

    assert result == expected


def test_summarize_article_retries_on_bedrock_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Bedrock失敗時にリトライすること。"""

    article = {
        "article_id": "test-001",
        "title": "Python入門",
        "summary": "記事本文",
    }
    app_settings = {
        "SUMMARY_ENABLED": True,
    }
    app_logger = logging.getLogger(__name__)

    call_count = 0

    def mock_invoke_bedrock(prompt, settings):
        nonlocal call_count
        call_count += 1
        raise BotoCoreError()

    monkeypatch.setattr(
        summarizer.bedrock_client,
        "invoke_bedrock",
        mock_invoke_bedrock,
    )
    monkeypatch.setattr(summarizer.time, "sleep", lambda seconds: None)

    summarizer.summarize_article(
        article,
        app_settings,
        app_logger,
    )

    assert call_count == summarizer.SUMMARY_MAX_RETRIES + 1


def test_summarize_article_returns_summary_after_retry_success(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """リトライ中に成功した場合、要約結果を返すこと。"""

    article = {
        "article_id": "test-001",
        "title": "Python入門",
        "summary": "記事本文",
    }
    app_settings = {
        "SUMMARY_ENABLED": True,
    }
    app_logger = logging.getLogger(__name__)

    call_count = 0
    expected = "- 要約1\n- 要約2\n- 要約3"

    def mock_invoke_bedrock(prompt, settings):
        nonlocal call_count
        call_count += 1

        if call_count == 1:
            raise BotoCoreError()

        return expected

    monkeypatch.setattr(
        summarizer.bedrock_client,
        "invoke_bedrock",
        mock_invoke_bedrock,
    )
    monkeypatch.setattr(summarizer.time, "sleep", lambda seconds: None)

    result = summarizer.summarize_article(
        article,
        app_settings,
        app_logger,
    )

    assert result == expected
    assert call_count == 2


def test_summarize_article_returns_failure_message_after_SUMMARY_MAX_RETRIES(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """リトライ上限到達後、固定文言を返し、エラーをログに記録すること。"""

    article = {
        "article_id": "test-001",
        "title": "Python入門",
        "summary": "記事本文",
    }
    app_settings = {
        "SUMMARY_ENABLED": True,
    }
    app_logger = logging.getLogger(__name__)

    def mock_invoke_bedrock(prompt, settings):
        raise BotoCoreError()

    monkeypatch.setattr(
        summarizer.bedrock_client,
        "invoke_bedrock",
        mock_invoke_bedrock,
    )
    monkeypatch.setattr(summarizer.time, "sleep", lambda seconds: None)

    with caplog.at_level(logging.ERROR):
        result = summarizer.summarize_article(
            article,
            app_settings,
            app_logger,
        )

    expected = summarizer.MSG_SUMMARY_GENERATION_FAILED.format(article_id="test-001")

    assert result == expected
    assert "要約の生成に失敗しました" in caplog.text


def test_summarize_article_returns_failure_message_when_template_not_found(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """テンプレートファイルが存在しない場合、固定文言を返し、エラーをログに記録すること。"""

    article = {
        "article_id": "test-001",
        "title": "Python入門",
        "summary": "記事本文",
    }
    app_settings = {
        "SUMMARY_ENABLED": True,
    }
    app_logger = logging.getLogger(__name__)

    def mock_load_template(template_path):
        raise FileNotFoundError("テンプレートファイルが見つかりません")

    monkeypatch.setattr(
        summarizer.utils,
        "load_template",
        mock_load_template,
    )

    with caplog.at_level(logging.ERROR):
        result = summarizer.summarize_article(
            article,
            app_settings,
            app_logger,
        )

    expected = summarizer.MSG_SUMMARY_GENERATION_FAILED.format(article_id="test-001")

    assert result == expected
    assert "テンプレートファイルが見つかりません" in caplog.text


def test_summarize_article_returns_failure_message_when_template_render_fails(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """テンプレート置換に失敗した場合、固定文言を返し、エラーをログに記録すること。"""

    article = {
        "article_id": "test-001",
        "title": "Python入門",
        "summary": "記事本文",
    }
    app_settings = {
        "SUMMARY_ENABLED": True,
    }
    app_logger = logging.getLogger(__name__)

    def mock_render_template(template, values):
        raise ValueError("テンプレートの書式が不正です")

    monkeypatch.setattr(
        summarizer.utils,
        "render_template",
        mock_render_template,
    )

    with caplog.at_level(logging.ERROR):
        result = summarizer.summarize_article(
            article,
            app_settings,
            app_logger,
        )

    expected = summarizer.MSG_SUMMARY_GENERATION_FAILED.format(article_id="test-001")

    assert result == expected
    assert "テンプレートの書式が不正です" in caplog.text


def test_summarize_article_returns_failure_message_when_unexpected_bedrock_error_occurs(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Bedrock呼び出し時に想定外の例外が発生した場合、固定文言を返し、エラーをログに記録すること。"""

    article = {
        "article_id": "test-001",
        "title": "Python入門",
        "summary": "記事本文",
    }
    app_settings = {
        "SUMMARY_ENABLED": True,
    }
    app_logger = logging.getLogger(__name__)

    def mock_invoke_bedrock(prompt, settings):
        raise RuntimeError("想定外のBedrockエラー")

    monkeypatch.setattr(
        summarizer.bedrock_client,
        "invoke_bedrock",
        mock_invoke_bedrock,
    )

    with caplog.at_level(logging.ERROR):
        result = summarizer.summarize_article(
            article,
            app_settings,
            app_logger,
        )

    expected = summarizer.MSG_SUMMARY_GENERATION_FAILED.format(article_id="test-001")

    assert result == expected
    assert "想定外のBedrockエラー" in caplog.text


def test_summarize_article_returns_failure_message_when_sleep_fails(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """リトライ待機中に例外が発生した場合、固定文言を返し、エラーをログに記録すること。"""

    article = {
        "article_id": "test-001",
        "title": "Python入門",
        "summary": "記事本文",
    }
    app_settings = {
        "SUMMARY_ENABLED": True,
    }
    app_logger = logging.getLogger(__name__)

    def mock_invoke_bedrock(prompt, settings):
        raise BotoCoreError()

    def mock_sleep(seconds):
        raise RuntimeError("リトライ待機に失敗しました")

    monkeypatch.setattr(
        summarizer.bedrock_client,
        "invoke_bedrock",
        mock_invoke_bedrock,
    )
    monkeypatch.setattr(summarizer.time, "sleep", mock_sleep)

    with caplog.at_level(logging.ERROR):
        result = summarizer.summarize_article(
            article,
            app_settings,
            app_logger,
        )

    expected = summarizer.MSG_SUMMARY_GENERATION_FAILED.format(article_id="test-001")

    assert result == expected
    assert "リトライ待機に失敗しました" in caplog.text
