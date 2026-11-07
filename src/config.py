import os
from pathlib import Path
from typing import Any

import boto3
import yaml
from dotenv import load_dotenv

# ローカル実行時の設定ファイルのパス（基本的に固定）
PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent
CONFIG_PATH: Path = PROJECT_ROOT / "local_config" / "config.yaml"
ENV_PATH: Path = PROJECT_ROOT / "local_config" / ".env"

# 「LAMBDA_ENVIRONMENT」のとりうる値
LAMBDA_ENVIRONMENT_VALUES: tuple[str, ...] = ("local", "aws")

# 環境変数の設定情報
CONFIG_SCHEMA: dict[str, dict[str, Any]] = {
    "AI_MODEL_ID": {
        "type": str,
        "required": True,  # Trueの場合、値が必須
        "default": None,
        "source": "env",  # AWS: Lambda環境変数から取得、local: config.yamlから取得
    },
    "SNS_TOPIC_ARN": {
        "type": str,
        "required": True,
        "default": None,
        "source": "env",
    },
    "DYNAMODB_TABLE_NAME": {
        "type": str,
        "required": True,
        "default": None,
        "source": "env",
    },
    "DYNAMODB_TTL_DAYS": {
        "type": int,
        "required": False,
        "default": 30,
        "source": "env",
    },
    "LOG_LEVEL": {
        "type": str,
        "required": False,
        "default": "INFO",  # 値が未設定だった場合、この値を使う
        "source": "env",
    },
    "MAX_PAGES_TO_FETCH": {
        "type": int,
        "required": False,
        "default": 1,
        "source": "env",
    },
    "TAG_STR": {
        "type": str,
        "required": False,
        "default": "python",
        "source": "env",
    },
    "ERROR_EMAIL_SUBJECT": {
        "type": str,
        "required": True,
        "default": None,
        "source": "env",
    },
    "MAX_ARTICLES_TO_POST": {
        "type": int,
        "required": False,
        "default": 1,
        "source": "env",
    },
    "PROCESS_MAX_RETRIES": {
        "type": int,
        "required": False,
        "default": 1,
        "source": "env",
    },
    "API_MAX_RETRIES": {
        "type": int,
        "required": False,
        "default": 3,
        "source": "env",
    },
    "SLACK_MAX_RETRIES": {
        "type": int,
        "required": False,
        "default": 3,
        "source": "env",
    },
    "SLACK_TIMEOUT": {
        "type": int,
        "required": False,
        "default": 30,
        "source": "env",
    },
    "SLACK_RETRY_INTERVAL": {
        "type": int,
        "required": False,
        "default": 2,
        "source": "env",
    },
    "SUMMARY_ENABLED": {
        "type": bool,
        "required": False,
        "default": False,
        "source": "env",
    },
    # SSM
    "SLACK_WEBHOOK_URL": {
        "type": str,
        "required": True,
        "default": None,
        "source": "ssm",  # AWS: SSMから取得、local: .envから取得
        "parameter_env": "SSM_SLACK_WEBHOOK_URL_NAME",
    },
    "ERROR_MAIL_TO": {
        "type": str,
        "required": True,
        "default": None,
        "source": "ssm",  # AWS: SSM、local: .env
        "parameter_env": "SSM_ERROR_MAIL_TO_NAME",
    },
}


# TODO: あとで考える
def validate_schema() -> None:
    """CONFIG_SCHEMAの定義自体を検証する"""


def validate_config(raw_config: dict[str, object]) -> dict[str, object]:
    """
    設定値の必須チェック、デフォルト値の適用、型変換を行った結果の辞書を返す

    Args:
        raw_config: 検証対象の設定値を格納した辞書。

    Returns:
        dict[str, object]: 検証・型変換後の設定値。

    Raises:
        ValueError: 必須項目が未設定の場合。
        ValueError: 設定値を指定された型に変換できない場合。"""
    config: dict[str, object] = {}

    for key, schema in CONFIG_SCHEMA.items():
        value = raw_config.get(key)

        # 必須項目のチェック
        if value is None or (isinstance(value, str) and not value.strip()):
            if schema["required"]:
                raise ValueError(f"必須の設定値が設定されていません: {key}")

            # 任意項目が未設定ならデフォルト値を使う
            value = schema["default"]

        # デフォルト値もNoneなら、そのまま格納する
        if value is None:
            config[key] = None
            continue

        # CONFIG_SCHEMAのtypeに従って型変換する
        expected_type = schema["type"]

        try:
            if expected_type is bool:
                if isinstance(value, bool):
                    converted_value = value
                elif isinstance(value, str):
                    normalized_value = value.strip().lower()
                    if normalized_value == "true":
                        converted_value = True
                    elif normalized_value == "false":
                        converted_value = False
                    else:
                        raise ValueError(f"真偽値として不正な設定値です: {key}={value}")
                else:
                    raise ValueError(f"真偽値として不正な設定値です: {key}={value}")
            else:
                converted_value = expected_type(value)

        except (TypeError, ValueError) as exc:
            raise ValueError(f"設定値の型変換に失敗しました: {key}={value!r}") from exc

        config[key] = converted_value

    return config


def get_ssm_parameter(name: str) -> str:
    """
    AWS Systems Manager Parameter Storeから設定値を取得する。

    Args:
        name: 取得対象のSSMパラメータ名。

    Returns:
        str: 取得したパラメータの値。

    Raises:
        botocore.exceptions.ClientError: SSMからの取得に失敗した場合。
        botocore.exceptions.BotoCoreError: AWS SDKの処理でエラーが発生した場合。
    """
    ssm = boto3.client("ssm")
    response = ssm.get_parameter(
        Name=name,
        WithDecryption=True,
    )
    return response["Parameter"]["Value"]


def load_config_from_local_files() -> dict[str, object]:
    """
    ローカルの設定ファイルから設定値を取得する。

    CONFIG_SCHEMAのsourceに応じて、config.yamlまたは.envから取得する。

    Returns:
        dict[str, object]: 取得した設定値。

    Raises:
        FileNotFoundError: config.yamlまたは.envが存在しない場合。
        OSError: 設定ファイルの読み込みに失敗した場合。
        yaml.YAMLError: config.yamlの書式が不正な場合。
        ValueError: 未対応の設定値取得元が指定されている場合。
    """
    # config.yaml の存在確認
    if not CONFIG_PATH.exists():
        raise FileNotFoundError(f"設定ファイルが見つかりません: {CONFIG_PATH}")
    # .env の存在確認
    if not ENV_PATH.exists():
        raise FileNotFoundError(f"設定ファイルが見つかりません: {ENV_PATH}")

    # config.yaml を読み込む
    with CONFIG_PATH.open("r", encoding="utf-8") as file:
        yaml_config = yaml.safe_load(file) or {}
    # .env から環境変数を読み込む
    load_dotenv(ENV_PATH)

    config: dict[str, object] = {}

    # CONFIG_SCHEMA の source に応じて値を取得する
    for key, schema in CONFIG_SCHEMA.items():
        if schema["source"] == "env":
            config[key] = yaml_config.get(key)
        elif schema["source"] == "ssm":
            config[key] = os.getenv(key)
        else:
            raise ValueError(f"未対応の設定値取得元です: {schema['source']}")
    return config


def load_config_from_aws() -> dict[str, object]:
    """
    AWS環境から設定値を取得する。
    CONFIG_SCHEMAのsourceに応じて、環境変数またはSSMから取得する。
    .envやconfig.yamlは読み込まない。

    Returns:
        dict[str, object]: 取得した設定値。

    Raises:
        ValueError: SSMパラメータ名を取得する環境変数が未定義の場合。
        ValueError: SSMパラメータ名が未設定の場合。
        ValueError: 未対応の設定値取得元が指定されている場合。
    """
    config: dict[str, object] = {}

    for key, schema in CONFIG_SCHEMA.items():
        if schema["source"] == "env":
            config[key] = os.getenv(key)

        elif schema["source"] == "ssm":
            parameter_env = schema.get("parameter_env")

            # parameter_envの定義がない場合はエラー
            if not parameter_env:
                raise ValueError(f"SSMパラメータ名を取得する環境変数が定義されていません: {key}")

            # SSMパラメータ名を環境変数から取得
            parameter_name = os.getenv(parameter_env)
            # SSMパラメータ名の先頭に "/" がなければ追加
            if parameter_name and not parameter_name.startswith("/"):
                parameter_name = f"/{parameter_name}"

            # SSMパラメータ名が未設定・空の場合はエラー
            if not parameter_name or not parameter_name.strip():
                raise ValueError(f"SSMパラメータ名が設定されていません: {parameter_env}")

            # SSMから設定値を取得
            config[key] = get_ssm_parameter(parameter_name)

        else:
            raise ValueError(f"未対応の設定値取得元です: {schema['source']}")

    return config


def load_config() -> dict[str, object]:
    """
    実行環境に応じて設定値を取得し、検証する。
    最初にLAMBDA_ENVIRONMENTを確認し、想定外の値の場合はエラーとする。
    設定値の取得・検証後、LAMBDA_ENVIRONMENT自身も設定に追加する。

    Returns:
        dict[str, object]: 検証済みの設定値。

    Raises:
        ValueError: LAMBDA_ENVIRONMENTが未設定または想定外の値の場合。
        ValueError: 設定値の検証に失敗した場合。
        FileNotFoundError: ローカルの設定ファイルが存在しない場合。
    """

    environment = os.getenv("LAMBDA_ENVIRONMENT")
    if environment not in LAMBDA_ENVIRONMENT_VALUES:
        values = ", ".join(LAMBDA_ENVIRONMENT_VALUES)
        raise ValueError(f"LAMBDA_ENVIRONMENTの値が不正です: {environment}。使用可能な値: {values}")

    if environment == "local":
        config = load_config_from_local_files()
    else:
        config = load_config_from_aws()

    # 設定を検証
    result_config = validate_config(config)
    # LAMBDA_ENVIRONMENTを追加
    result_config["LAMBDA_ENVIRONMENT"] = environment

    return result_config
