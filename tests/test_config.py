from pathlib import Path
from unittest.mock import MagicMock, Mock, patch

import pytest

import src.config as config


@pytest.fixture(autouse=True)
def clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """各テストの実行前に設定関連の環境変数をクリアする"""
    keys = {"LAMBDA_ENVIRONMENT"}

    for key, schema in config.CONFIG_SCHEMA.items():
        keys.add(key)

        parameter_env = schema.get("parameter_env")
        if parameter_env:
            keys.add(parameter_env)

    for key in keys:
        monkeypatch.delenv(key, raising=False)


def test_load_config_with_local_config_success(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    load_config() のテスト（ローカル実行時）
    local ではload_config_from_local_files()を呼び出し、環境名を含めて返す
    ファイルの読み込み方法自体は検証しない
    """
    monkeypatch.setenv("LAMBDA_ENVIRONMENT", "local")
    # 設定ファイルの読み込み処理は別テストで検証するため、ここでは戻り値を差し替える
    mock_load_config_from_local_files = Mock(
        return_value={
            "AI_MODEL_ID": "test-model",
            "SNS_TOPIC_ARN": "test-topic",
            "DYNAMODB_TABLE_NAME": "test-table",
            "ERROR_EMAIL_SUBJECT": "Error occurred",
            "SLACK_WEBHOOK_URL": "https://hooks.slack.com/services/test",
            "ERROR_MAIL_TO": "admin@example.com",
        }
    )
    monkeypatch.setattr(
        config,
        "load_config_from_local_files",
        mock_load_config_from_local_files,
    )

    # load_config_from_aws() の結果を差し替え
    mock_load_config_from_aws = Mock()
    monkeypatch.setattr(
        config,
        "load_config_from_aws",
        mock_load_config_from_aws,
    )

    result = config.load_config()

    # local用の設定読み込み処理が呼び出されること
    mock_load_config_from_local_files.assert_called_once_with()

    # AWS用の設定読み込み処理は呼び出されないこと
    mock_load_config_from_aws.assert_not_called()

    # 読み込み結果の確認
    assert result["AI_MODEL_ID"] == "test-model"
    assert result["SNS_TOPIC_ARN"] == "test-topic"
    assert result["DYNAMODB_TABLE_NAME"] == "test-table"
    assert result["ERROR_EMAIL_SUBJECT"] == "Error occurred"
    assert result["SLACK_WEBHOOK_URL"] == "https://hooks.slack.com/services/test"
    assert result["ERROR_MAIL_TO"] == "admin@example.com"
    # 最終的に LAMBDA_ENVIRONMENT が含まれていること
    assert result["LAMBDA_ENVIRONMENT"] == "local"


def test_load_config_with_aws_success(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    load_config() のテスト（aws実行時）
    aws環境ではload_config_from_aws()を呼び出し、環境名を含めて返す
    """
    monkeypatch.setenv("LAMBDA_ENVIRONMENT", "aws")

    # load_config_from_local_files() の結果を差し替え
    mock_load_config_from_local_files = Mock()
    monkeypatch.setattr(
        config,
        "load_config_from_local_files",
        mock_load_config_from_local_files,
    )

    # load_config_from_aws() の結果を差し替え
    mock_load_config_from_aws = Mock(
        return_value={
            # 環境変数から取得する設定
            "AI_MODEL_ID": "test-model",
            "SNS_TOPIC_ARN": "test-topic",
            "DYNAMODB_TABLE_NAME": "test-table",
            "ERROR_EMAIL_SUBJECT": "Error occurred",
            # SSMから取得する設定
            "SLACK_WEBHOOK_URL": "https://hooks.slack.com/services/test",
            "ERROR_MAIL_TO": "admin@example.com",
        }
    )
    monkeypatch.setattr(
        config,
        "load_config_from_aws",
        mock_load_config_from_aws,
    )

    result = config.load_config()

    # AWS用の設定読み込み処理が呼び出されること
    mock_load_config_from_aws.assert_called_once_with()

    # local用の設定読み込み処理は呼び出されないこと
    mock_load_config_from_local_files.assert_not_called()

    # 読み込み結果の確認
    assert result["AI_MODEL_ID"] == "test-model"
    assert result["SNS_TOPIC_ARN"] == "test-topic"
    assert result["DYNAMODB_TABLE_NAME"] == "test-table"
    assert result["ERROR_EMAIL_SUBJECT"] == "Error occurred"
    assert result["SLACK_WEBHOOK_URL"] == ("https://hooks.slack.com/services/test")
    assert result["ERROR_MAIL_TO"] == "admin@example.com"
    # 最終的に LAMBDA_ENVIRONMENT が含まれていること
    assert result["LAMBDA_ENVIRONMENT"] == "aws"


@pytest.mark.parametrize(
    ("key", "value", "expected"),
    [
        ("MAX_ARTICLES_TO_POST", "10", 10),
        ("SUMMARY_ENABLED", "true", True),
        ("SUMMARY_ENABLED", "false", False),
    ],
)
def test_load_config_converts_config_value_types(
    monkeypatch: pytest.MonkeyPatch,
    key: str,
    value: str,
    expected: int | bool,
) -> None:
    """設定値をCONFIG_SCHEMAで定義した型に変換する"""
    monkeypatch.setenv("LAMBDA_ENVIRONMENT", "aws")
    monkeypatch.setenv("AI_MODEL_ID", "test-model")
    monkeypatch.setenv("SNS_TOPIC_ARN", "test-topic")
    monkeypatch.setenv("DYNAMODB_TABLE_NAME", "test-table")
    monkeypatch.setenv("ERROR_EMAIL_SUBJECT", "Error occurred")
    monkeypatch.setenv("SSM_SLACK_WEBHOOK_URL_NAME", "slack-webhook")
    monkeypatch.setenv("SSM_ERROR_MAIL_TO_NAME", "error-mail-to")
    monkeypatch.setenv(key, value)

    # SSMへの接続は行わず、取得結果だけを差し替える。
    with patch("src.config.get_ssm_parameter") as mock_get_ssm_parameter:
        mock_get_ssm_parameter.side_effect = [
            "webhook",
            "admin@example.com",
        ]
        result = config.load_config()

    assert result[key] == expected
    assert type(result[key]) is type(expected)


def test_load_config_uses_default_values(monkeypatch: pytest.MonkeyPatch) -> None:
    """任意項目が未設定の場合は、スキーマで定義したデフォルト値を使用する"""
    monkeypatch.setenv("LAMBDA_ENVIRONMENT", "aws")
    monkeypatch.setenv("AI_MODEL_ID", "test-model")
    monkeypatch.setenv("SNS_TOPIC_ARN", "test-topic")
    monkeypatch.setenv("DYNAMODB_TABLE_NAME", "test-table")
    monkeypatch.setenv("ERROR_EMAIL_SUBJECT", "Error occurred")
    monkeypatch.setenv("SSM_SLACK_WEBHOOK_URL_NAME", "slack-webhook")
    monkeypatch.setenv("SSM_ERROR_MAIL_TO_NAME", "error-mail-to")

    # get_ssm_parameter() 自体をモックに置き換える
    with patch("src.config.get_ssm_parameter") as mock_get_ssm_parameter:
        mock_get_ssm_parameter.side_effect = [
            "webhook",
            "admin@example.com",
        ]
        result = config.load_config()

    # 必須ではない項目にデフォルト値が入っていること
    for key, schema in config.CONFIG_SCHEMA.items():
        if not schema["required"]:
            assert result[key] == schema["default"]
            assert type(result[key]) is schema["type"]


def test_load_config_raises_when_ssm_parameter_environment_is_not_defined(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """SSMパラメータ名を取得する環境変数名が未定義の場合にValueErrorを送出"""
    monkeypatch.setenv("LAMBDA_ENVIRONMENT", "aws")
    schema = config.CONFIG_SCHEMA.copy()
    schema["SLACK_WEBHOOK_URL"] = {
        **config.CONFIG_SCHEMA["SLACK_WEBHOOK_URL"],
        "parameter_env": None,
    }
    monkeypatch.setattr(config, "CONFIG_SCHEMA", schema)

    with pytest.raises(
        ValueError,
        match="SSMパラメータ名を取得する環境変数が定義されていません",
    ):
        config.load_config()


def test_load_config_raises_when_ssm_parameter_name_is_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """SSMパラメータ名を取得する環境変数の値が未設定の場合にValueErrorを送出する。"""
    monkeypatch.setenv("LAMBDA_ENVIRONMENT", "aws")
    monkeypatch.setenv("SSM_SLACK_WEBHOOK_URL_NAME", "")

    with pytest.raises(
        ValueError,
        match="SSMパラメータ名が設定されていません",
    ):
        config.load_config()


@pytest.mark.parametrize("lambda_environment", ["", "staging", "dev"])
def test_load_config_raises_when_environment_is_unsupported(
    monkeypatch: pytest.MonkeyPatch,
    lambda_environment: str,
) -> None:
    """未対応の環境名が指定された場合にValueErrorを送出"""
    monkeypatch.setenv("LAMBDA_ENVIRONMENT", lambda_environment)

    with pytest.raises(
        ValueError,
        match=(
            rf"LAMBDA_ENVIRONMENTの値が不正です: {lambda_environment}。"
            r"使用可能な値: local, aws"
        ),
    ):
        config.load_config()


def test_load_config_raises_when_ssm_parameter_cannot_be_retrieved(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """SSMパラメータの取得に失敗した場合に例外を呼び出し元へ伝える"""
    monkeypatch.setenv("LAMBDA_ENVIRONMENT", "aws")
    monkeypatch.setenv("AI_MODEL_ID", "test-model")
    monkeypatch.setenv("SNS_TOPIC_ARN", "test-topic")
    monkeypatch.setenv("DYNAMODB_TABLE_NAME", "test-table")
    monkeypatch.setenv("ERROR_EMAIL_SUBJECT", "Error occurred")
    monkeypatch.setenv("SSM_SLACK_WEBHOOK_URL_NAME", "slack-webhook")
    monkeypatch.setenv("SSM_ERROR_MAIL_TO_NAME", "error-mail-to")

    # get_ssm_parameter() 自体をモックに置き換える
    with patch(
        "src.config.get_ssm_parameter",
        side_effect=RuntimeError("SSM unavailable"),
    ):
        with pytest.raises(RuntimeError, match="SSM unavailable"):
            config.load_config()


def test_get_ssm_parameter_returns_parameter_value() -> None:
    """SSMから取得したパラメータ値を返す"""
    ssm_parameter_name = "/test-parameter"
    ssm_parameter_value = "test-secret"

    mock_ssm = MagicMock()  # テスト用のオブジェクト
    # 元のAWS SDKのSSMクライアントのget_parameterの結果を置き換え
    mock_ssm.get_parameter.return_value = {"Parameter": {"Value": ssm_parameter_value}}

    with patch("src.config.boto3.client", return_value=mock_ssm):
        result = config.get_ssm_parameter(ssm_parameter_name)
    assert result == ssm_parameter_value

    # SSMの呼び出し方（元のAWS SDKのSSMクライアントのget_parameter）が正しいか
    # （指定の引数で ちょうど1回呼ばれたか）を確認
    mock_ssm.get_parameter.assert_called_once_with(
        Name=ssm_parameter_name,
        WithDecryption=True,
    )


def test_get_ssm_parameter_propagates_ssm_error() -> None:
    """SSMの取得処理で発生した例外をそのまま呼び出し元へ伝える"""
    mock_ssm = MagicMock()
    # get_parameter() 自体（元のAWS SDKのSSMクライアントのget_parameter）をモックに置き換える
    mock_ssm.get_parameter.side_effect = RuntimeError("SSM unavailable")

    with patch("src.config.boto3.client", return_value=mock_ssm):
        with pytest.raises(RuntimeError, match="SSM unavailable"):
            config.get_ssm_parameter("/test-parameter")


def test_load_config_from_local_files_raises_when_config_file_is_missing(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """config.yaml が存在しない場合にFileNotFoundErrorを送出"""

    monkeypatch.setattr(config, "CONFIG_PATH", tmp_path / "config.yaml")

    # FileNotFoundError が発生することを確認
    with pytest.raises(FileNotFoundError, match="設定ファイルが見つかりません"):
        config.load_config_from_local_files()


def test_load_config_from_local_files_raises_when_env_file_is_missing(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """.env が存在しない場合にFileNotFoundErrorを送出"""
    # config.yaml は存在する状態にする
    config_path = tmp_path / "config.yaml"
    config_path.write_text("{}", encoding="utf-8")

    # .env は存在しないパスを指定する
    env_path = Path("/nonexistent/.env")

    monkeypatch.setattr(config, "CONFIG_PATH", config_path)
    monkeypatch.setattr(config, "ENV_PATH", env_path)

    # FileNotFoundError が発生することを確認
    with pytest.raises(FileNotFoundError, match="設定ファイルが見つかりません"):
        config.load_config_from_local_files()


def test_load_config_from_local_files_reads_yaml_and_dotenv(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """YAMLと.envからローカル設定を取得する"""
    config_file = tmp_path / "config.yaml"
    config_file.write_text(
        """
AI_MODEL_ID: test-model
SNS_TOPIC_ARN: test-topic
DYNAMODB_TABLE_NAME: test-table
ERROR_EMAIL_SUBJECT: Error occurred
MAX_ARTICLES_TO_POST: 10
SUMMARY_ENABLED: true
""",
        encoding="utf-8",
    )

    env_file = tmp_path / ".env"
    env_file.write_text(
        """
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/test
ERROR_MAIL_TO=admin@example.com
""",
        encoding="utf-8",
    )

    monkeypatch.setattr(config, "CONFIG_PATH", config_file)
    monkeypatch.setattr(config, "ENV_PATH", env_file)

    result = config.load_config_from_local_files()

    # source="env" の設定は config.yaml から取得する
    assert result["AI_MODEL_ID"] == "test-model"
    assert result["SNS_TOPIC_ARN"] == "test-topic"
    assert result["DYNAMODB_TABLE_NAME"] == "test-table"
    assert result["ERROR_EMAIL_SUBJECT"] == "Error occurred"
    assert result["MAX_ARTICLES_TO_POST"] == 10
    assert result["SUMMARY_ENABLED"] is True

    # source="ssm" の設定は .env から取得する
    assert result["SLACK_WEBHOOK_URL"] == "https://hooks.slack.com/services/test"
    assert result["ERROR_MAIL_TO"] == "admin@example.com"


def test_load_config_from_local_files_does_not_call_ssm(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """ローカル設定の読み込みではAWSのSSMを呼び出さない"""
    config_file = tmp_path / "config.yaml"
    config_file.write_text(
        """
AI_MODEL_ID: test-model
SNS_TOPIC_ARN: test-topic
DYNAMODB_TABLE_NAME: test-table
ERROR_EMAIL_SUBJECT: Error occurred
""",
        encoding="utf-8",
    )

    env_file = tmp_path / ".env"
    env_file.write_text(
        """
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/test
ERROR_MAIL_TO=admin@example.com
""",
        encoding="utf-8",
    )

    monkeypatch.setattr(config, "CONFIG_PATH", config_file)
    monkeypatch.setattr(config, "ENV_PATH", env_file)

    with patch.object(config, "get_ssm_parameter") as mock_get_ssm:
        config.load_config_from_local_files()

    mock_get_ssm.assert_not_called()  # メソッドが呼び出しされないことを確認


def make_valid_raw_config() -> dict[str, object]:
    """CONFIG_SCHEMAに沿った、型変換可能なテスト用設定辞書を作成する"""
    raw_config: dict[str, object] = {}

    for key, schema in config.CONFIG_SCHEMA.items():
        value_type = schema["type"]

        if value_type is str:
            raw_config[key] = "test-value"
        elif value_type is int:
            raw_config[key] = "10"
        elif value_type is float:
            raw_config[key] = "1.5"
        elif value_type is bool:
            raw_config[key] = "true"

    return raw_config


def test_validate_config_converts_config_value_types() -> None:
    """CONFIG_SCHEMAで定義した型に従って設定値を変換する。"""
    raw_config = make_valid_raw_config()
    raw_config["MAX_ARTICLES_TO_POST"] = "10"
    raw_config["SUMMARY_ENABLED"] = "true"

    result = config.validate_config(raw_config)

    assert result["MAX_ARTICLES_TO_POST"] == 10
    assert isinstance(result["MAX_ARTICLES_TO_POST"], int)
    assert result["SUMMARY_ENABLED"] is True


def test_validate_config_converts_false_string_to_false() -> None:
    """文字列のfalseをbool型のFalseに変換する。"""
    raw_config = make_valid_raw_config()
    raw_config["SUMMARY_ENABLED"] = "false"

    result = config.validate_config(raw_config)

    assert result["SUMMARY_ENABLED"] is False


def test_validate_config_uses_default_values_for_optional_items() -> None:
    """未設定の任意項目にデフォルト値を適用する。"""
    raw_config = make_valid_raw_config()

    # 必須項目以外を未設定にする
    for key, schema in config.CONFIG_SCHEMA.items():
        if not schema["required"]:
            raw_config[key] = None

    result = config.validate_config(raw_config)
    # デフォルト値が定義されている項目を確認する
    for key, schema in config.CONFIG_SCHEMA.items():
        if not schema["required"]:
            assert result[key] == schema["default"]


def test_validate_config_raises_when_required_value_is_none() -> None:
    """必須項目の値がNoneの場合にValueErrorを送出"""
    raw_config = make_valid_raw_config()
    # 先頭の必須項目1つをNoneに変更
    required_key = next(key for key, schema in config.CONFIG_SCHEMA.items() if schema["required"])
    raw_config[required_key] = None
    # エラー発生を確認
    with pytest.raises(ValueError):
        config.validate_config(raw_config)


@pytest.mark.parametrize("value", ["", "   "])
def test_validate_config_raises_when_required_string_is_blank(
    value: str,
) -> None:
    """必須の文字列項目が空文字または空白だけの場合にValueErrorを送出"""
    raw_config = make_valid_raw_config()
    required_string_key = next(
        key
        for key, schema in config.CONFIG_SCHEMA.items()
        if schema["required"] and schema["type"] is str
    )
    raw_config[required_string_key] = value

    with pytest.raises(ValueError):
        config.validate_config(raw_config)


def test_validate_config_raises_when_integer_value_is_invalid() -> None:
    """整数に変換できない値の場合にValueErrorを送出"""
    raw_config = make_valid_raw_config()
    raw_config["MAX_ARTICLES_TO_POST"] = "not-a-number"

    with pytest.raises(ValueError):
        config.validate_config(raw_config)


@pytest.mark.parametrize("value", ["yes", "no", "1"])
def test_validate_config_raises_when_boolean_value_is_invalid(
    value: str,
) -> None:
    """trueまたはfalse以外の文字列の場合にValueErrorを送出"""
    raw_config = make_valid_raw_config()
    raw_config["SUMMARY_ENABLED"] = value  # "type": bool,のものにbool以外を代入

    with pytest.raises(ValueError):
        config.validate_config(raw_config)


def test_load_config_from_aws_reads_environment_and_ssm_values(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    load_config_from_aws() のテスト
    AWS環境では環境変数とSSMから設定値を取得する。
    """
    # CONFIG_SCHEMAの設定をモック
    monkeypatch.setattr(
        config,
        "CONFIG_SCHEMA",
        {
            "LOG_LEVEL": {
                "type": str,
                "required": False,
                "default": "INFO",
                "source": "env",
            },
            "SLACK_WEBHOOK_URL": {
                "type": str,
                "required": True,
                "default": None,
                "source": "ssm",
                "parameter_env": "SSM_SLACK_WEBHOOK_URL_NAME",
            },
        },
    )
    # 実際の環境変数をモック（こちらが取得されるはず）
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    expected_name = "/my-app/slack-webhook-url"
    expected_value = "https://hooks.slack.com/services/test"
    monkeypatch.setenv(
        "SSM_SLACK_WEBHOOK_URL_NAME",
        expected_name,
    )

    # get_ssm_parameter()自体をモックに差し替える
    mock_get_ssm_parameter = Mock(return_value=(expected_value))
    monkeypatch.setattr(
        config,  # 差し替え対象の関数があるモジュール
        "get_ssm_parameter",  # 差し替える関数の名前
        mock_get_ssm_parameter,  # 差し替え後に使う処理
    )
    # テスト対象を実行
    result = config.load_config_from_aws()

    # 結果を確認
    assert result == {
        "LOG_LEVEL": "DEBUG",
        "SLACK_WEBHOOK_URL": expected_value,
    }
    # 想定する引数（"/my-app/slack-webhook-url"）が渡されたか、呼び出し回数がちょうど1回だったか
    mock_get_ssm_parameter.assert_called_once_with(expected_name)


@pytest.mark.parametrize(
    "parameter_name, expected_name",
    [
        (
            "my-app/slack-webhook-url",  # name の先頭に/なし
            "/my-app/slack-webhook-url",
        ),
        (
            "/my-app/slack-webhook-url",  # name の先頭に/あり
            "/my-app/slack-webhook-url",
        ),
    ],
)
def test_load_config_from_aws_normalizes_ssm_parameter_name(
    monkeypatch: pytest.MonkeyPatch,
    parameter_name: str,
    expected_name: str,
) -> None:
    """SSMパラメータ名の先頭にスラッシュがある場合もない場合も正規化する。"""
    # CONFIG_SCHEMA をテスト用に差し替え
    monkeypatch.setattr(
        config,
        "CONFIG_SCHEMA",
        {
            "SLACK_WEBHOOK_URL": {
                "type": str,
                "required": True,
                "default": None,
                "source": "ssm",
                "parameter_env": "SSM_SLACK_WEBHOOK_URL_NAME",
            },
        },
    )

    monkeypatch.setenv(
        "SSM_SLACK_WEBHOOK_URL_NAME",
        parameter_name,
    )

    mock_ssm = Mock(return_value="https://hooks.slack.com/services/test")
    monkeypatch.setattr(
        config,
        "get_ssm_parameter",
        mock_ssm,
    )

    result = config.load_config_from_aws()

    assert result == {
        "SLACK_WEBHOOK_URL": "https://hooks.slack.com/services/test",
    }
    mock_ssm.assert_called_once_with(expected_name)


def test_load_config_from_aws_does_not_load_dotenv(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    load_config_from_aws() が load_dotenv() を呼び出さないこと
    （AWS環境では.envを読み込まない）
    """
    monkeypatch.setattr(
        config,
        "CONFIG_SCHEMA",
        {
            "LOG_LEVEL": {
                "type": str,
                "required": False,
                "default": "INFO",
                "source": "env",
            },
        },
    )

    # load_dotenv()をモックに差し替える
    mock_load_dotenv = Mock()
    monkeypatch.setattr(
        config,
        "load_dotenv",
        mock_load_dotenv,
    )
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")

    result = config.load_config_from_aws()

    assert result == {"LOG_LEVEL": "DEBUG"}
    mock_load_dotenv.assert_not_called()


def test_load_config_from_aws_raises_when_ssm_parameter_name_is_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """SSMパラメータ名が未設定の場合はValueErrorを送出し、SSMを呼び出さない。"""
    monkeypatch.setattr(
        config,
        "CONFIG_SCHEMA",
        {
            "SLACK_WEBHOOK_URL": {
                "type": str,
                "required": True,
                "default": None,
                "source": "ssm",
                "parameter_env": "SSM_SLACK_WEBHOOK_URL_NAME",
            },
        },
    )
    # 環境変数 SSM_SLACK_WEBHOOK_URL_NAME を削除
    monkeypatch.delenv(
        "SSM_SLACK_WEBHOOK_URL_NAME",
        raising=False,
    )
    # get_ssm_parameter()をモックに差し替える
    mock_get_ssm_parameter = Mock()
    monkeypatch.setattr(
        config,
        "get_ssm_parameter",
        mock_get_ssm_parameter,
    )
    # SSMパラメータ名が環境変数に設定されていなければ、ValueError
    with pytest.raises(ValueError):
        config.load_config_from_aws()
    # SSM取得関数は呼び出されないこと
    mock_get_ssm_parameter.assert_not_called()
