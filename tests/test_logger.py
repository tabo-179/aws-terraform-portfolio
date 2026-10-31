# import src.config as config
import src.logger as src_logger


def test_local_environment_writes_to_file(tmp_path, monkeypatch, capsys):
    """
    ローカル環境ではログがファイルと標準出力に出力されること
    """
    log_file_path = tmp_path / "app.log"

    app_settings = {
        "LAMBDA_ENVIRONMENT": "local",
        "LOG_LEVEL": "INFO",
    }
    # 「LOCAL_LOG_PATH」の値をモック
    monkeypatch.setattr(src_logger, "LOCAL_LOG_PATH", str(log_file_path))

    logger = src_logger.setup_logger(app_settings)
    logger.info("ログです")

    for handler in logger.handlers:
        handler.flush()

    # ファイルへの出力を確認
    assert log_file_path.exists()
    assert "ログです" in log_file_path.read_text(encoding="utf-8")

    # 標準出力への出力を確認
    captured = capsys.readouterr()
    assert "ログです" in captured.out


def test_aws_environment_writes_to_stdout(capsys):
    """AWS環境ではログが標準出力に出力されること。"""

    app_settings = {
        "LAMBDA_ENVIRONMENT": "aws",
        "LOG_LEVEL": "INFO",
    }

    logger = src_logger.setup_logger(app_settings)
    logger.info("AWSのログです")

    # capsys：プログラムの標準出力・標準エラー出力を捕まえるための機能
    captured = capsys.readouterr()
    assert "AWSのログです" in captured.out
    assert captured.err == ""


def test_aws_environment_does_not_include_timestamp(capsys):
    """AWS環境ではログに日時が付かないこと。"""

    app_settings = {
        "LAMBDA_ENVIRONMENT": "aws",
        "LOG_LEVEL": "INFO",
    }

    logger = src_logger.setup_logger(app_settings)
    logger.info("AWSのログです")

    captured = capsys.readouterr()

    assert captured.out.strip() == "[INFO] AWSのログです"


def test_log_level_info_excludes_debug(capsys):
    """ログレベルがINFOの場合、DEBUGログは出力されないこと。"""

    app_settings = {
        "LAMBDA_ENVIRONMENT": "aws",
        "LOG_LEVEL": "INFO",
    }

    logger = src_logger.setup_logger(app_settings)

    logger.debug("デバッグログです")
    logger.info("通常ログです")

    captured = capsys.readouterr()

    assert "デバッグログです" not in captured.out  # 下限がINFOのため.debugは出力されない
    assert "[INFO] 通常ログです" in captured.out


def test_handlers_are_not_duplicated(capsys):
    """setup_logger()を複数回呼んでもHandlerが重複しないこと。"""

    app_settings = {
        "LAMBDA_ENVIRONMENT": "aws",
        "LOG_LEVEL": "INFO",
    }

    src_logger.setup_logger(app_settings)
    logger = src_logger.setup_logger(app_settings)

    logger.info("ログです")

    captured = capsys.readouterr()

    assert captured.out.count("ログです") == 1
    assert len(logger.handlers) == 1


def test_exception_logs_stack_trace(capsys):
    """logger.exception()で例外情報とスタックトレースが出力されること。"""

    app_settings = {
        "LAMBDA_ENVIRONMENT": "aws",
        "LOG_LEVEL": "INFO",
    }

    logger = src_logger.setup_logger(app_settings)

    try:
        raise ValueError("テスト用の例外です")
    except ValueError:
        logger.exception("処理に失敗しました")

    captured = capsys.readouterr()

    assert "[ERROR] 処理に失敗しました" in captured.out
    assert "ValueError: テスト用の例外です" in captured.out
    assert "Traceback (most recent call last)" in captured.out
