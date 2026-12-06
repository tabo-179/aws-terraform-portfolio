import time
from pathlib import Path

from botocore.exceptions import BotoCoreError, ClientError

import bedrock_client
import utils

# import src.bedrock_client as bedrock_client
# import src.utils as utils


# TODO: ここを変更した場合、storage/article_processor.pyも見直しが必要
MSG_SUMMARY_GENERATION_FAILED = "要約の生成に失敗しました。記事ID={article_id}"
MSG_SUMMARY_DISABLED = "要約フラグがOFFになっています。"

# TODO: あとで環境変数に入れておくか？
# リトライ設定
SUMMARY_MAX_RETRIES = 3  # Bedrock要約のリトライ回数
SUMMARY_RETRY_INTERVAL = 5  # Bedrock要約のリトライ間隔

TEMPLATE_PATH = Path(__file__).resolve().parent / "templates" / "summary_prompt.txt"


# TODO: ここを変更した場合、storage/article_processor.pyも見直しが必要
def summarize_article(
    article: dict[str, str],
    app_settings: dict,
    app_logger,
) -> str:
    """
    記事本文をBedrockで要約する。

    Args:
        article: 要約対象の記事情報
        app_settings: アプリケーション設定
        app_logger: アプリケーションロガー

    Returns:
        ・生成された要約
        ・要約フラグOFF時は固定文言
        ・要約失敗時は固定文言
    """

    if not app_settings["SUMMARY_ENABLED"]:
        return MSG_SUMMARY_DISABLED

    try:
        template = utils.load_template(TEMPLATE_PATH)
        prompt = utils.render_template(
            template,
            {"text": article["summary"]},
        )

        for attempt in range(SUMMARY_MAX_RETRIES + 1):
            try:
                return bedrock_client.invoke_bedrock(prompt, app_settings)

            # リトライで解消可能性のあるエラーの場合はリトライ
            except ClientError, BotoCoreError:
                if attempt == SUMMARY_MAX_RETRIES:
                    raise

                warn_msg = (
                    "Bedrockの要約に失敗しました。リトライします"
                    f"（{attempt + 1}/{SUMMARY_MAX_RETRIES}）。"
                    f"記事ID={article['article_id']}"
                )

                app_logger.warning(
                    warn_msg,
                    exc_info=True,
                )
                time.sleep(SUMMARY_RETRY_INTERVAL)

    except Exception:
        err_msg = MSG_SUMMARY_GENERATION_FAILED.format(article_id=article["article_id"])
        # 捕捉した例外の詳細とトレースバック（エラー発生箇所までの呼び出し履歴）をログに出力する
        app_logger.exception(err_msg)
        return err_msg
