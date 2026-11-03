from pathlib import Path

import utils

# テンプレートディレクトリ
TEMPLATE_DIR = Path(__file__).resolve().parent / "templates"

# テンプレートファイル
ITEM_MESSAGE_TEMPLATE_PATH = TEMPLATE_DIR / "item_message.txt"
MAIN_MESSAGE_TEMPLATE_PATH = TEMPLATE_DIR / "main_message.txt"


def create_item_message(
    article: dict[str, str],
    index: int,
    articles_count: int,
) -> str:
    """
    個別記事のSlackメッセージを生成する。

    Args:
        article: 記事情報を格納した辞書。
        index: 記事の表示順序（1始まり）。
        articles_count: 記事の総数。

    Returns:
        str: 生成したSlackメッセージ。

    Raises:
        FileNotFoundError: テンプレートファイルが存在しない場合。
        UnicodeDecodeError: テンプレートファイルの文字コードが不正な場合。
        OSError: テンプレートファイルの読み込みに失敗した場合。
        KeyError: テンプレート内の変数に対応するキーが存在しない場合。
        ValueError: テンプレートの書式が不正な場合。
    """
    template: str = utils.load_template(ITEM_MESSAGE_TEMPLATE_PATH)

    values: dict[str, str] = {
        **article,
        "index": str(index),
        "articles_count": str(articles_count),
    }

    return utils.render_template(template, values)


def create_main_message(articles: list[dict[str, str]]) -> str:
    """
    複数記事をまとめたSlackメッセージを生成する。

    Args:
        articles: 記事情報を格納した辞書のリスト。

    Returns:
        str: 生成したSlackメッセージ。

    Raises:
        FileNotFoundError: テンプレートファイルが存在しない場合。
        UnicodeDecodeError: テンプレートファイルの文字コードが不正な場合。
        OSError: テンプレートファイルの読み込みに失敗した場合。
        KeyError: テンプレート内の変数に対応するキーが存在しない場合。
        ValueError: テンプレートの書式が不正な場合。
    """
    articles_count: int = len(articles)

    item_messages: list[str] = [
        create_item_message(
            article,
            index=index,
            articles_count=articles_count,
        )
        for index, article in enumerate(articles, start=1)  # indexは1始まり
    ]

    template: str = utils.load_template(MAIN_MESSAGE_TEMPLATE_PATH)

    values: dict[str, str] = {
        "articles_count": str(articles_count),
        "articles": "\n".join(item_messages),
    }

    return utils.render_template(template, values)
