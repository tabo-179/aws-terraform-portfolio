from typing import Any

import boto3
from botocore.exceptions import ClientError


def initialize_dynamodb(app_settings: dict) -> Any:
    """
    DynamoDBのテーブルを初期化する。

    Args:
        app_settings: アプリケーション設定

    Returns:
        DynamoDBのTableオブジェクト

    Raises:
        botocore.exceptions.ClientError:
            テーブルが存在しない場合など、AWS SDKでエラーが発生した場合。
    """
    dynamodb = boto3.resource("dynamodb")
    table = dynamodb.Table(app_settings["DYNAMODB_TABLE_NAME"])
    table.load()

    return table


def get_dynamodb_item(article_id: str, app_settings: dict) -> dict | None:
    """
    指定した記事IDの記事データをDynamoDBから取得する。

    Args:
        article_id: 取得する記事のID
        app_settings: アプリケーション設定

    Returns:
        記事データ。記事が存在しない場合はNone。

    Raises:
        botocore.exceptions.ClientError:
            DynamoDBでエラーが発生した場合。
    """
    table = initialize_dynamodb(app_settings)
    response = table.get_item(Key={"article_id": article_id})

    return response.get("Item")


def put_dynamodb_item(
    article: dict[str, str],
    app_settings: dict,
) -> bool:
    """
    記事データをDynamoDBに保存する。

    Args:
        article: 保存する記事データ
        app_settings: アプリケーション設定

    Returns:
        ・保存に成功した場合はTrue、既に重複記事がある場合はFalse。
        ・ConditionalCheckFailedException（保存前の条件チェックでのエラー）が発生した場合はFalse
        （AWS SDK上は ClientError の一種）

    Raises:
        botocore.exceptions.ClientError:
            ConditionalCheckFailedException以外のDynamoDBの操作でエラーが発生した場合。
            （保存結果を正常に確認できなかった、またはDB操作に問題が発生したなど）
    """
    table = initialize_dynamodb(app_settings)

    try:
        # 保存時の最終的な重複防止として条件（記事IDの有無）を指定
        table.put_item(
            Item=article,
            ConditionExpression="attribute_not_exists(article_id)",
        )
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            return False
        raise

    return True


def exists_article(article_id: str, app_settings: dict) -> bool:
    """
    指定した記事IDの記事がDynamoDBに存在するか確認する。

    Args:
        article_id: 確認する記事のID
        app_settings: アプリケーション設定

    Returns:
        記事が存在する場合はTrue、存在しない場合はFalse。

    Raises:
        botocore.exceptions.ClientError:
            DynamoDBでエラーが発生した場合。
    """
    return get_dynamodb_item(article_id, app_settings) is not None


def save_article(article: dict[str, str], app_settings: dict) -> bool:
    """
    記事データをDynamoDBに保存する。

    Args:
        article: 保存する記事データ
        app_settings: アプリケーション設定

    Returns:
        保存成功の場合はTrue、既に重複記事がある場合はFalse。

    Raises:
        botocore.exceptions.ClientError:
            DynamoDBの操作でエラーが発生した場合。
    """
    return put_dynamodb_item(article, app_settings)
