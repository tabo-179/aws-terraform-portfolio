import pytest
from botocore.exceptions import ClientError

import src.storage.dynamodb_client as dynamodb_client


def test_initialize_dynamodb_success(monkeypatch: pytest.MonkeyPatch) -> None:
    """テーブルが存在する場合、Tableオブジェクトを返すことを確認する。"""
    app_settings = {
        "DYNAMODB_TABLE_NAME": "test_articles",
    }

    called = {}

    class FakeTable:
        def load(self):
            """テーブルの存在確認を再現する。"""
            called["load"] = called.get("load", 0) + 1

    fake_table = FakeTable()

    class FakeDynamodb:
        def Table(self, table_name: str):
            """指定されたテーブルのオブジェクトを返す。"""
            called["table_name"] = table_name
            return fake_table

    def fake_resource(service_name: str):
        """DynamoDBリソースを返す。"""
        called["service_name"] = service_name
        return FakeDynamodb()

    monkeypatch.setattr(
        dynamodb_client.boto3,
        "resource",
        fake_resource,
    )

    actual_table = dynamodb_client.initialize_dynamodb(app_settings)

    assert actual_table is fake_table
    assert called["service_name"] == "dynamodb"
    assert called["table_name"] == "test_articles"
    assert called["load"] == 1


def test_initialize_dynamodb_table_not_found(monkeypatch: pytest.MonkeyPatch) -> None:
    """テーブルが存在しない場合、例外が呼び出し元へ伝播することを確認する。"""
    app_settings = {
        "DYNAMODB_TABLE_NAME": "not_found_articles",
    }

    class FakeTable:
        def load(self):
            """テーブルが存在しない状態を再現する。"""
            raise Exception("テーブルが見つかりません。")

    class FakeDynamodb:
        def Table(self, table_name: str):
            """テーブルオブジェクトを返す。"""
            return FakeTable()

    def fake_resource(service_name: str):
        """DynamoDBリソースを返す。"""
        return FakeDynamodb()

    monkeypatch.setattr(
        dynamodb_client.boto3,
        "resource",
        fake_resource,
    )

    with pytest.raises(Exception, match="テーブルが見つかりません。"):
        dynamodb_client.initialize_dynamodb(app_settings)


def test_get_dynamodb_item_success(monkeypatch: pytest.MonkeyPatch) -> None:
    """記事が存在する場合、取得した記事データを返すことを確認する。"""
    article_id = "test_article_id"
    app_settings = {
        "DYNAMODB_TABLE_NAME": "test_articles",
    }
    expected_article = {
        "article_id": article_id,
        "title": "テスト記事",
        "url": "https://example.com",
        "created_at": "2026-11-08T10:00:00+09:00",
        "summary": "テスト記事の要約",
        "expires_at": 1794100000,
    }
    called = {}

    class FakeTable:
        def get_item(self, Key: dict) -> dict:
            """指定された記事IDに対応する記事データを返す。"""
            called["key"] = Key
            return {"Item": expected_article}

    def fake_initialize_dynamodb(app_settings: dict):
        """テスト用のTableオブジェクトを返す。"""
        return FakeTable()

    monkeypatch.setattr(
        dynamodb_client,
        "initialize_dynamodb",
        fake_initialize_dynamodb,
    )

    actual_article = dynamodb_client.get_dynamodb_item(
        article_id,
        app_settings,
    )

    assert actual_article == expected_article
    assert called["key"] == {"article_id": article_id}


def test_get_dynamodb_item_not_found(monkeypatch: pytest.MonkeyPatch) -> None:
    """記事が存在しない場合、Noneを返すことを確認する。"""
    article_id = "not_found_article_id"
    app_settings = {
        "DYNAMODB_TABLE_NAME": "test_articles",
    }

    class FakeTable:
        def get_item(self, Key: dict) -> dict:
            """記事が存在しない状態を再現する。"""
            return {}

    def fake_initialize_dynamodb(app_settings: dict):
        """テスト用のTableオブジェクトを返す。"""
        return FakeTable()

    monkeypatch.setattr(
        dynamodb_client,
        "initialize_dynamodb",
        fake_initialize_dynamodb,
    )

    actual_article = dynamodb_client.get_dynamodb_item(
        article_id,
        app_settings,
    )

    assert actual_article is None


def test_get_dynamodb_item_error(monkeypatch: pytest.MonkeyPatch) -> None:
    """DynamoDBでエラーが発生した場合、例外が呼び出し元へ伝播することを確認する。"""
    article_id = "test_article_id"
    app_settings = {
        "DYNAMODB_TABLE_NAME": "test_articles",
    }

    class FakeTable:
        def get_item(self, Key: dict) -> dict:
            """DynamoDBのエラーを再現する。"""
            raise Exception("DynamoDBの取得に失敗しました。")

    def fake_initialize_dynamodb(app_settings: dict):
        """テスト用のTableオブジェクトを返す。"""
        return FakeTable()

    monkeypatch.setattr(
        dynamodb_client,
        "initialize_dynamodb",
        fake_initialize_dynamodb,
    )

    # TODO: 実際のAWS SDKの例外に合わせるなら、
    # 将来的には ClientError を使ったテストにしたほうがいいかもしれない
    with pytest.raises(
        Exception,
        match="DynamoDBの取得に失敗しました。",
    ):
        dynamodb_client.get_dynamodb_item(article_id, app_settings)


def test_put_dynamodb_item_success(monkeypatch: pytest.MonkeyPatch) -> None:
    """記事の保存に成功した場合、Trueを返すことを確認する。"""
    article = {
        "article_id": "test_article_id",
        "title": "テスト記事",
        "url": "https://example.com",
        "created_at": "2026-11-08T10:00:00+09:00",
        "summary": "テスト記事の要約",
        "expires_at": "1794100000",
    }
    app_settings = {
        "DYNAMODB_TABLE_NAME": "test_articles",
    }
    called = {}

    class FakeTable:
        def put_item(self, Item: dict, ConditionExpression: str) -> None:
            """保存時に渡された記事データと条件式を記録する。"""
            called["item"] = Item
            called["condition_expression"] = ConditionExpression

    def fake_initialize_dynamodb(app_settings: dict):
        """テスト用のTableオブジェクトを返す。"""
        return FakeTable()

    monkeypatch.setattr(
        dynamodb_client,
        "initialize_dynamodb",
        fake_initialize_dynamodb,
    )

    actual_result = dynamodb_client.put_dynamodb_item(article, app_settings)

    assert actual_result is True
    assert called["item"] == article
    assert called["condition_expression"] == "attribute_not_exists(article_id)"


def test_put_dynamodb_item_already_exists(monkeypatch: pytest.MonkeyPatch) -> None:
    """記事が既に存在する（=Putの条件が満たされない）場合、Falseを返すことを確認する。"""
    article = {
        "article_id": "test_article_id",
        "title": "テスト記事",
        "url": "https://example.com",
        "created_at": "2026-11-08T10:00:00+09:00",
        "summary": "テスト記事の要約",
        "expires_at": "1794100000",
    }
    app_settings = {
        "DYNAMODB_TABLE_NAME": "test_articles",
    }

    class FakeTable:
        def put_item(self, Item: dict, ConditionExpression: str) -> None:
            """記事が既に存在する状態を再現する。"""
            raise ClientError(
                error_response={
                    "Error": {
                        "Code": "ConditionalCheckFailedException",
                        "Message": "条件式が満たされませんでした。",
                    }
                },
                operation_name="PutItem",
            )

    def fake_initialize_dynamodb(app_settings: dict):
        """テスト用のTableオブジェクトを返す。"""
        return FakeTable()

    monkeypatch.setattr(
        dynamodb_client,
        "initialize_dynamodb",
        fake_initialize_dynamodb,
    )

    actual_result = dynamodb_client.put_dynamodb_item(
        article,
        app_settings,
    )

    assert actual_result is False


def test_put_dynamodb_item_error(monkeypatch: pytest.MonkeyPatch):
    """重複以外のDynamoDBエラーが発生した場合、例外が伝播することを確認する。"""
    from botocore.exceptions import ClientError

    article = {
        "article_id": "test-001",
        "title": "テスト記事",
        "url": "https://example.com",
        "created_at": "2026-11-08T00:00:00+09:00",
        "summary": "テスト要約",
        "expires_at": "1794100000",
    }
    app_settings = {"DYNAMODB_TABLE_NAME": "test-table"}

    class FakeTable:
        def put_item(self, Item, ConditionExpression):
            raise ClientError(
                {
                    "Error": {
                        "Code": "ProvisionedThroughputExceededException",
                        "Message": "スループット上限を超えました。",
                    }
                },
                "PutItem",
            )

    def fake_initialize_dynamodb(app_settings):
        return FakeTable()

    monkeypatch.setattr(
        dynamodb_client,
        "initialize_dynamodb",
        fake_initialize_dynamodb,
    )

    with pytest.raises(ClientError) as exc_info:
        dynamodb_client.put_dynamodb_item(article, app_settings)

    assert exc_info.value.response["Error"]["Code"] == "ProvisionedThroughputExceededException"


def test_exists_article_true(monkeypatch: pytest.MonkeyPatch):
    """記事が存在する場合にTrueを返すことを確認する。"""
    article_id = "test-001"
    app_settings = {"DYNAMODB_TABLE_NAME": "test-table"}

    def fake_get_dynamodb_item(article_id, app_settings):
        return {
            "article_id": article_id,
            "title": "テスト記事",
        }

    monkeypatch.setattr(
        dynamodb_client,
        "get_dynamodb_item",
        fake_get_dynamodb_item,
    )

    result = dynamodb_client.exists_article(article_id, app_settings)

    assert result is True


def test_exists_article_false(monkeypatch: pytest.MonkeyPatch):
    """記事が存在しない場合にFalseを返すことを確認する。"""
    article_id = "test-001"
    app_settings = {"DYNAMODB_TABLE_NAME": "test-table"}

    def fake_get_dynamodb_item(article_id, app_settings):
        return None

    monkeypatch.setattr(
        dynamodb_client,
        "get_dynamodb_item",
        fake_get_dynamodb_item,
    )

    result = dynamodb_client.exists_article(article_id, app_settings)

    assert result is False


def test_exists_article_error(monkeypatch: pytest.MonkeyPatch):
    """DynamoDBの取得時にエラーが発生した場合、例外が伝播することを確認する。"""
    article_id = "test-001"
    app_settings = {"DYNAMODB_TABLE_NAME": "test-table"}

    def fake_get_dynamodb_item(article_id, app_settings):
        raise Exception("DynamoDBの取得に失敗しました。")

    monkeypatch.setattr(
        dynamodb_client,
        "get_dynamodb_item",
        fake_get_dynamodb_item,
    )

    with pytest.raises(Exception, match="DynamoDBの取得に失敗しました。"):
        dynamodb_client.exists_article(article_id, app_settings)


def test_save_article_success(monkeypatch: pytest.MonkeyPatch):
    """記事の保存に成功した場合、Trueを返すことを確認する。"""
    article = {
        "article_id": "test-001",
        "title": "テスト記事",
        "url": "https://example.com",
        "created_at": "2026-11-08T00:00:00+09:00",
        "summary": "テスト要約",
        "expires_at": "1794100000",
    }
    app_settings = {"DYNAMODB_TABLE_NAME": "test-table"}
    called_args = {}

    def fake_put_dynamodb_item(article, app_settings):
        called_args["article"] = article
        called_args["app_settings"] = app_settings
        return True

    monkeypatch.setattr(
        dynamodb_client,
        "put_dynamodb_item",
        fake_put_dynamodb_item,
    )

    result = dynamodb_client.save_article(article, app_settings)

    assert result is True
    assert called_args["article"] == article
    assert called_args["app_settings"] == app_settings


def test_save_article_already_exists(monkeypatch: pytest.MonkeyPatch):
    """記事が既に存在する場合、Falseを返すことを確認する。"""
    article = {
        "article_id": "test-001",
        "title": "テスト記事",
        "url": "https://example.com",
        "created_at": "2026-11-08T00:00:00+09:00",
        "summary": "テスト要約",
        "expires_at": "1794100000",
    }
    app_settings = {"DYNAMODB_TABLE_NAME": "test-table"}

    def fake_put_dynamodb_item(article, app_settings):
        return False

    monkeypatch.setattr(
        dynamodb_client,
        "put_dynamodb_item",
        fake_put_dynamodb_item,
    )

    result = dynamodb_client.save_article(article, app_settings)

    assert result is False


def test_save_article_error(monkeypatch: pytest.MonkeyPatch):
    """DynamoDBの保存時にエラーが発生した場合、例外が伝播することを確認する。"""
    article = {
        "article_id": "test-001",
        "title": "テスト記事",
        "url": "https://example.com",
        "created_at": "2026-11-08T00:00:00+09:00",
        "summary": "テスト要約",
        "expires_at": "1794100000",
    }
    app_settings = {"DYNAMODB_TABLE_NAME": "test-table"}

    def fake_put_dynamodb_item(article, app_settings):
        raise Exception("DynamoDBの保存に失敗しました。")

    monkeypatch.setattr(
        dynamodb_client,
        "put_dynamodb_item",
        fake_put_dynamodb_item,
    )

    with pytest.raises(Exception, match="DynamoDBの保存に失敗しました。"):
        dynamodb_client.save_article(article, app_settings)
