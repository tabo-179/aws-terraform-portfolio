import boto3
import pytest

# from src.bedrock_client import invoke_bedrock
import src.bedrock_client as bedrock_client


def test_invoke_bedrock_success(monkeypatch):
    """Bedrockへのリクエストが成功し、生成テキストが返ることを確認する。"""

    prompt = "この記事を3行で要約してください"
    app_settings = {"AI_MODEL_ID": "test-model-id"}
    expected_text = "要約の1行目\n要約の2行目\n要約の3行目"

    call_args = {}

    # Bedrock Runtimeクライアントのモック
    class MockBedrockClient:
        def converse(self, **kwargs):
            """Bedrockへのリクエストを記録し、テスト用レスポンスを返す。"""
            call_args.update(kwargs)
            return {"output": {"message": {"content": [{"text": expected_text}]}}}

    def mock_boto3_client(service_name):
        """Bedrock Runtimeクライアントの生成を差し替える。"""
        assert service_name == "bedrock-runtime"
        return MockBedrockClient()

    monkeypatch.setattr(boto3, "client", mock_boto3_client)

    result = bedrock_client.invoke_bedrock(prompt, app_settings)

    assert result == expected_text


def test_invoke_bedrock_raises_exception_on_api_error(monkeypatch: pytest.MonkeyPatch) -> None:
    """Bedrock APIの呼び出しで例外が発生した場合、例外が呼び出し元へ伝播することを確認する。"""

    def mock_boto3_client(service_name: str):
        """Bedrockクライアントの代わりにAPIエラーを発生させる。"""

        class MockBedrockClient:
            def converse(self, **kwargs):
                """Bedrock APIの呼び出しを再現して例外を発生させる。"""
                raise RuntimeError("API呼び出しエラー")

        return MockBedrockClient()

    monkeypatch.setattr(boto3, "client", mock_boto3_client)

    with pytest.raises(RuntimeError, match="API呼び出しエラー"):
        bedrock_client.invoke_bedrock(
            prompt="テスト用プロンプト",
            app_settings={"AI_MODEL_ID": "test-model-id"},
        )


def test_invoke_bedrock_raises_exception_on_invalid_response(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Bedrockから不正な形式のレスポンスが返された場合、例外が呼び出し元へ伝播することを確認する。"""

    def mock_boto3_client(service_name: str):
        """不正なレスポンスを返すBedrockクライアントを用意する。"""

        class MockBedrockClient:
            def converse(self, **kwargs) -> dict:
                """不正な形式のレスポンスを返す。"""
                return {}

        return MockBedrockClient()

    monkeypatch.setattr(boto3, "client", mock_boto3_client)

    with pytest.raises(KeyError):
        bedrock_client.invoke_bedrock(
            prompt="テスト用プロンプト",
            app_settings={"AI_MODEL_ID": "test-model-id"},
        )


def test_parse_response_success() -> None:
    """正常なレスポンスから生成テキストを取得できることを確認する。"""
    response = {"output": {"message": {"content": [{"text": "生成された要約です。"}]}}}

    result = bedrock_client.parse_response(response)

    assert result == "生成された要約です。"


def test_parse_response_raises_key_error_on_missing_key() -> None:
    """必要なキーが存在しない場合、KeyErrorが送出されることを確認する。"""
    response = {}

    with pytest.raises(KeyError):
        bedrock_client.parse_response(response)


def test_parse_response_raises_index_error_on_empty_content() -> None:
    """contentが空の場合、IndexErrorが送出されることを確認する。"""
    response = {"output": {"message": {"content": []}}}

    with pytest.raises(IndexError):
        bedrock_client.parse_response(response)


def test_parse_response_raises_type_error_on_non_string_text() -> None:
    """textが文字列ではない場合、TypeErrorが送出されることを確認する。"""
    response = {"output": {"message": {"content": [{"text": 123}]}}}

    with pytest.raises(TypeError):
        bedrock_client.parse_response(response)
