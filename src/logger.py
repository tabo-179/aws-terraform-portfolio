import logging
import sys

# ローカル実行時のログファイルのパス（基本的に固定）
LOCAL_LOG_PATH = "app.log"


def setup_logger(app_settings):
    """
    ロガー（ログを出力するための窓口）を初期化する。

    Args:
        app_settings (dict): アプリケーション設定

    Returns:
        logging.Logger: 初期化したロガー
    """
    logger = logging.getLogger("app")  # appという名前（名前は任意）のロガーを取得
    logger.setLevel(app_settings["LOG_LEVEL"])

    # 既存のハンドラー（ログの出力先を担当するもの）を削除
    # 初期化を繰り返すとハンドラーが蓄積する可能性があるため削除
    for handler in list(logger.handlers):
        logger.removeHandler(handler)  # ロガーから外す
        handler.close()  # ハンドラーが使用していたリソースを解放

    # ローカル環境ではファイルに出力
    if app_settings["LAMBDA_ENVIRONMENT"] == "local":
        # ファイルにログを書き込むためのハンドラー
        handler = logging.FileHandler(LOCAL_LOG_PATH, encoding="utf-8")
        # フォーマッターを作成
        formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
    # AWS環境（ローカル以外）では標準出力に出力
    else:
        handler = logging.StreamHandler(sys.stdout)  # 標準出力に出力する設定
        formatter = logging.Formatter("[%(levelname)s] %(message)s")

    handler.setFormatter(formatter)  # フォーマッターをハンドラーに設定
    logger.addHandler(handler)  # ロガーにハンドラーを追加する

    return logger
