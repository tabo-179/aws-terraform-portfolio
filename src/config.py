import os
from pathlib import Path

import boto3
import yaml
from dotenv import load_dotenv

# ローカル実行時の設定ファイルのパス（基本的に固定）
PROJECT_ROOT = (
    Path(__file__).resolve().parent.parent
)  # config.py の場所を基準に設定ファイルを参照する
CONFIG_PATH = PROJECT_ROOT / "local_config" / "config.yaml"
ENV_PATH = PROJECT_ROOT / "local_config" / ".env"

# 「LAMBDA_ENVIRONMENT」のとりうる値
LAMBDA_ENVIRONMENT_VALUES = ("local", "aws")

# 環境変数の設定情報
CONFIG_SCHEMA = {
    "AI_MODEL_ID": {
        "type": str,
        "required": True,  # Trueの場合、値が必須
        "default": None,
        "source": "env",  # AWS: Lambda環境変数、local: config.yaml
    },
    "SNS_TOPIC_ARN": {
        "type": str,
        "required": True,
        "default": None,
        "source": "env",
    },
    "DYNAMDB_TABLE_NAME": {
        "type": str,
        "required": True,
        "default": None,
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
        "source": "ssm",  # AWS: SSM、local: .env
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


def validate_config(raw_config: dict) -> dict:
    """必須チェック・デフォルト値適用・型変換を行う"""
    config = {}

    for key, schema in CONFIG_SCHEMA.items():
        value = raw_config.get(key)

        # 必須項目のチェック
        if value is None or (isinstance(value, str) and not value.strip()):
            if schema["required"]:
                raise ValueError(f"Required config '{key}' is missing")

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
                        raise ValueError(f"Invalid boolean value for '{key}': {value}")
                else:
                    raise ValueError(f"Invalid boolean value for '{key}': {value}")
            else:
                converted_value = expected_type(value)

        except (TypeError, ValueError) as exc:
            raise ValueError(f"Invalid value for config '{key}': {value!r}") from exc

        config[key] = converted_value

    return config


def get_ssm_parameter(name: str) -> str:
    """AWS Systems Manager Parameter Storeから値を取得する"""
    ssm = boto3.client("ssm")
    response = ssm.get_parameter(
        Name=name,
        WithDecryption=True,
    )
    return response["Parameter"]["Value"]


# TODO: ローカルにファイルがない場合の対応まだ
def load_config_from_local_files() -> dict:
    """
    ローカルの設定ファイルから設定を取得する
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

    config = {}

    # CONFIG_SCHEMA の source に応じて値を取得する
    for key, schema in CONFIG_SCHEMA.items():
        if schema["source"] == "env":
            config[key] = yaml_config.get(key)
        elif schema["source"] == "ssm":
            config[key] = os.getenv(key)
        else:
            raise ValueError(f"Unsupported config source: {schema['source']}")
    return config


def load_config_from_aws() -> dict:
    """
    AWS環境から設定を取得する
    ・CONFIG_SCHEMAよりも実際の環境変数を優先する
    ・.envもyamlも読み込まない
    ・SSMパラメータ名が環境変数に設定されていなければ、ValueError が発生する。
    """
    config = {}

    for key, schema in CONFIG_SCHEMA.items():
        if schema["source"] == "env":
            config[key] = os.getenv(key)

        elif schema["source"] == "ssm":
            parameter_env = schema.get("parameter_env")

            # parameter_envの定義がない場合はエラー
            if not parameter_env:
                raise ValueError(f"SSM parameter environment variable name is missing: {key}")

            # SSMパラメータ名を環境変数から取得
            parameter_name = os.getenv(parameter_env)
            # とった値の先頭に "/" がなければ追加
            if parameter_name and not parameter_name.startswith("/"):
                parameter_name = f"/{parameter_name}"

            # SSMパラメータ名が未設定・空の場合はエラー
            if not parameter_name or not parameter_name.strip():
                raise ValueError(f"SSM parameter name is missing: {parameter_env}")

            # SSMから設定値を取得
            config[key] = get_ssm_parameter(parameter_name)

        else:
            raise ValueError(f"Unsupported config source: {schema['source']}")

    return config


def load_config() -> dict:
    """
    実行環境の指定（LAMBDA_ENVIRONMENT）に応じて設定を読み込む
    最初の「LAMBDA_ENVIRONMENT」チェックで想定外の値ならその時点でエラー
    最後にLAMBDA_ENVIRONMENT自身も追加する
    """

    environment = os.getenv("LAMBDA_ENVIRONMENT")
    if environment not in LAMBDA_ENVIRONMENT_VALUES:
        values = ", ".join(LAMBDA_ENVIRONMENT_VALUES)
        raise ValueError(f"LAMBDA_ENVIRONMENT={environment}. LAMBDA_ENVIRONMENT must be :{values}")

    if environment == "local":
        config = load_config_from_local_files()
    else:
        config = load_config_from_aws()

    # 設定を検証
    result_config = validate_config(config)
    # LAMBDA_ENVIRONMENTを追加
    result_config["LAMBDA_ENVIRONMENT"] = environment

    return result_config
