import logging
import sys
from pathlib import Path

# ローカル実行時のログファイルのパス（基本的に固定）
PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent
LOCAL_LOG_PATH: Path = PROJECT_ROOT / "app.log"


def setup_logger(app_settings: dict[str, object]) -> logging.Logger:
    """
    アプリケーションで使用するロガー（ログを出力するための窓口）を初期化する。
    標準出力へのログ出力を設定し、ローカル環境の場合はログファイルへの出力も追加する。
    既存のハンドラーを削除してから再設定することで、ハンドラーの重複登録を防止する。

    Args:
        app_settings (dict[str, Any]): アプリケーション設定。
            LOG_LEVELにはログレベル、
            LAMBDA_ENVIRONMENTには実行環境を指定する。

    Returns:
        logging.Logger: 初期化したアプリケーション用ロガー。
    """
    logger = logging.getLogger("app")  # appという名前（名前は任意）のロガーを取得
    logger.setLevel(app_settings["LOG_LEVEL"])

    # root loggerへのログの伝播を止める
    logger.propagate = False

    # 既存のハンドラー（ログの出力先を担当するもの）を削除
    # 初期化を繰り返すとハンドラーが蓄積する可能性があるため削除
    for handler in list(logger.handlers):
        logger.removeHandler(handler)  # ロガーから外す
        handler.close()  # ハンドラーが使用していたリソースを解放

    stream_handler = logging.StreamHandler(sys.stdout)  # 標準出力に出力する設定
    formatter = logging.Formatter("[%(levelname)s] %(message)s")
    stream_handler.setFormatter(formatter)  # フォーマッターをハンドラーに設定
    logger.addHandler(stream_handler)  # ロガーにハンドラーを追加する

    # ローカル環境ではファイルにも出力
    if app_settings["LAMBDA_ENVIRONMENT"] == "local":
        # フォーマッターを作成
        formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
        # ファイルにログを書き込むためのハンドラー
        file_handler = logging.FileHandler(LOCAL_LOG_PATH, encoding="utf-8")
        file_handler.setFormatter(formatter)  # フォーマッターをファイル出力用ハンドラーに設定
        logger.addHandler(file_handler)  # ロガーにファイル出力用ハンドラーを追加する

    return logger
