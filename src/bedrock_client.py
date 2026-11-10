import boto3

# 「AIにどのように文章を生成させるか」を調整する設定
INFERENCE_CONFIG = {
    "maxTokens": 500,  # 生成する最大トークン数=回答の長さ
    "temperature": 0.2,  # 文章のランダム性=回答のばらつき
    "topP": 0.9,  # 単語選択の確率範囲=回答の多様性
}


def invoke_bedrock(prompt: str, app_settings: dict) -> str:
    """
    Bedrockにプロンプトを送信し、生成テキストを取得する。

    Args:
        prompt: Bedrockに送信するプロンプト
        app_settings: アプリケーション設定

    Returns:
        生成されたテキスト

    Raises:
        Bedrockの通信エラーが発生した場合は、その例外を送出する。
    """
    client = boto3.client("bedrock-runtime")

    response = client.converse(
        modelId=app_settings["AI_MODEL_ID"],
        messages=[
            {
                "role": "user",
                "content": [{"text": prompt}],
            }
        ],
        inferenceConfig=INFERENCE_CONFIG,
    )

    return parse_response(response)


def parse_response(response: dict) -> str:
    """
    Bedrockのレスポンスから生成テキストを取得する。

    Args:
        response: Bedrock Converse APIのレスポンス。

    Returns:
        生成されたテキスト。

    Raises:
        TypeError: 生成テキストが文字列ではない場合。
    """
    text = response["output"]["message"]["content"][0]["text"]

    if not isinstance(text, str):
        raise TypeError("生成テキストが文字列ではありません。")

    return text
