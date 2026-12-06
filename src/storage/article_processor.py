import logging
import sys
from collections.abc import Callable
from datetime import datetime, timedelta, timezone
from pathlib import Path

# 親（src）も検索パスに含める
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import summarizer


def calculate_ttl(
    days: int = 0,
    hours: int = 0,
    minutes: int = 0,
) -> int:
    """
    指定した日数・時間・分数からTTLを計算する。

    Args:
        days: 加算する日数。
        hours: 加算する時間。
        minutes: 加算する分数。

    Returns:
        int: Unixタイムスタンプ。
    """
    expires_at: datetime = datetime.now(timezone.utc) + timedelta(
        days=days,
        hours=hours,
        minutes=minutes,
    )

    return int(expires_at.timestamp())


def validate_article(article: dict[str, str]) -> bool:
    """
    記事データが有効か検証する。

    Args:
        article: 検証する記事データ。

    Returns:
        bool: データに記事IDが存在し、空文字でない場合はTrue。
              それ以外の場合はFalse。
    """
    article_id: str = article.get("article_id", "")

    return bool(article_id)


def process_articles(
    articles: list[dict[str, str]],
    exists_article: Callable[[str, dict], bool],
    save_article: Callable[[dict[str, str], dict], bool],
    app_settings: dict,
    app_logger: logging.Logger,
) -> list[dict[str, str]]:
    """
    記事の重複確認、検証、要約、TTL計算、保存を行う。

    Args:
        articles: 処理対象の記事一覧。
        exists_article: 記事の重複確認関数。
        save_article: 記事の保存関数。
        app_settings: アプリケーション設定辞書。
        app_logger: アプリケーションで使用するロガー。

    Returns:
        list[dict[str, str]]:
            保存に成功した記事一覧。

    Raises:
        KeyError:
            app_settingsに必要な設定キーが存在しない場合。
        ValueError:
            設定値を整数に変換できない場合。
        Exception:
            記事の重複確認、要約生成などで例外が発生した場合。
            ただし、記事の保存処理で発生した例外は捕捉してログに記録し、
            次の記事の処理を継続する。
    """
    saved_articles: list[dict[str, str]] = []

    max_articles_to_post: int = int(app_settings["MAX_ARTICLES_TO_POST"])

    for article in articles:
        if len(saved_articles) >= max_articles_to_post:
            app_logger.debug(
                f"指定の保存件数（{max_articles_to_post}）に達したため、記事の処理を終了します。"
            )
            break

        if not validate_article(article):
            app_logger.debug(
                "記事データに必要な情報が含まれていないため、この記事はスキップします。"
            )
            continue

        article_id: str = article["article_id"]
        # 保存済みの記事はスキップ
        if exists_article(article_id, app_settings):
            app_logger.debug(f"既に保存済みの記事のためスキップします。：article_id={article_id}")
            continue

        # TODO: これで合整合性とれてるか見直し
        # 要約失敗のケースは要約メソッド内部で処理する
        article["summary"] = summarizer.summarize_article(
            article,
            app_settings,
            app_logger,
        )

        # TTLを設定
        article["expires_at"] = str(calculate_ttl(days=int(app_settings["DYNAMODB_TTL_DAYS"])))

        # 記事を保存
        is_saved: bool = False
        try:
            is_saved = save_article(article, app_settings)
        except Exception:
            app_logger.exception(f"記事の保存に失敗しました。article_id={article_id}")
            continue

        # 保存成功した記事だけを通知対象に追加
        if is_saved:
            saved_articles.append(article.copy())
        else:
            app_logger.debug(
                f"記事の保存に失敗したため、通知には含めません。article_id={article_id}"
            )

    return saved_articles
