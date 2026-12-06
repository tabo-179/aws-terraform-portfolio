import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import slack_message


def test_create_item_message_success() -> None:
    """
    記事情報と記事番号から正しいメッセージを生成すること。
    """
    article: dict[str, str] = {
        "id": "12345",  # テンプレート側では使われていないキー
        "title": "Pythonの便利な使い方",
        "url": "https://qiita.com/example",
        "created_at": "2026-11-02T10:00:00+09:00",  # テンプレート側では使われていないキー
        "summary": "Pythonの便利な使い方を紹介した記事です。",
    }

    expected: str = (
        "（1／5）Pythonの便利な使い方\n"
        "https://qiita.com/example\n"
        "【要約すると...】\n"
        "Pythonの便利な使い方を紹介した記事です。\n"
        "-----------------------"
    )

    actual: str = slack_message.create_item_message(
        article,
        index=1,
        articles_count=5,
    )

    assert actual == expected


def test_create_item_message_template_not_found(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    テンプレートファイルが存在しない場合にFileNotFoundErrorが発生すること。

    Args:
        monkeypatch: テスト中の定数を一時的に差し替えるpytestの機能。

    Returns:
        None
    """
    article: dict[str, str] = {
        "title": "Pythonの便利な使い方",
        "url": "https://qiita.com/example",
        "summary": "Pythonの便利な使い方を紹介した記事です。",
    }

    missing_template: Path = slack_message.TEMPLATE_DIR / "not_found.txt"

    monkeypatch.setattr(
        slack_message,
        "ITEM_MESSAGE_TEMPLATE_PATH",
        missing_template,
    )

    with pytest.raises(FileNotFoundError):
        slack_message.create_item_message(
            article,
            index=1,
            articles_count=5,
        )


def test_create_item_message_missing_template_variable() -> None:
    """
    テンプレートで必要なキーが、記事情報側に無い場合にKeyErrorが発生すること。

    Returns:
        None
    """
    article: dict[str, str] = {
        "url": "https://qiita.com/example",
        "summary": "Pythonの便利な使い方を紹介した記事です。",
    }

    with pytest.raises(KeyError):
        slack_message.create_item_message(
            article,
            index=1,
            articles_count=5,
        )


def test_create_main_message_success() -> None:
    """
    複数の記事情報から正しいSlackメッセージを生成すること。

    Returns:
        None
    """
    articles: list[dict[str, str]] = [
        {
            "title": "Pythonの便利な使い方",
            "url": "https://qiita.com/example1",
            "summary": "Pythonの便利な使い方を紹介した記事です。",
        },
        {
            "title": "Pythonの新機能",
            "url": "https://qiita.com/example2",
            "summary": "Pythonの新機能を紹介した記事です。",
        },
    ]

    expected: str = (
        "今回の新着記事：2\n"
        "-----------------------\n"
        "（1／2）Pythonの便利な使い方\n"
        "https://qiita.com/example1\n"
        "【要約すると...】\n"
        "Pythonの便利な使い方を紹介した記事です。\n"
        "-----------------------\n"
        "（2／2）Pythonの新機能\n"
        "https://qiita.com/example2\n"
        "【要約すると...】\n"
        "Pythonの新機能を紹介した記事です。\n"
        "-----------------------"
    )

    actual: str = slack_message.create_main_message(articles)

    assert actual == expected


def test_create_main_message_no_articles() -> None:
    """
    記事が0件の場合、新着記事がない旨のメッセージを生成すること。

    Returns:
        None
    """
    articles: list[dict[str, str]] = []

    expected: str = (
        f"今回の新着記事：0\n-----------------------\n{slack_message.NO_ARTICLES_MESSAGE}"
    )

    actual: str = slack_message.create_main_message(articles)

    assert actual == expected


def test_create_main_message_template_not_found(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    メインテンプレートが存在しない場合にFileNotFoundErrorが発生すること。

    Args:
        monkeypatch: テスト中の定数を一時的に差し替えるpytestの機能。

    Returns:
        None
    """
    articles: list[dict[str, str]] = [
        {
            "title": "Pythonの便利な使い方",
            "url": "https://qiita.com/example",
            "summary": "Pythonの便利な使い方を紹介した記事です。",
        }
    ]

    missing_template: Path = slack_message.TEMPLATE_DIR / "not_found.txt"

    monkeypatch.setattr(
        slack_message,
        "MAIN_MESSAGE_TEMPLATE_PATH",
        missing_template,
    )

    with pytest.raises(FileNotFoundError):
        slack_message.create_main_message(articles)
