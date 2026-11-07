import csv
from pathlib import Path

# ローカル実行時のログファイルのパス（基本的に固定）、ルートディレクトリに出力する
PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent.parent
LOCAL_TSV_PATH: Path = PROJECT_ROOT / "{table_name}.tsv"

# TODO: 定数が今後増えるようなら、定数用のファイルを別途置くことを検討する
TSV_COLUMNS: list[str] = [
    "article_id",
    "title",
    "url",
    "created_at",
    "summary",
    "expires_at",
]


def initialize_tsv(app_settings: dict) -> None:
    """
    TSVファイルが存在しない場合、新規作成してヘッダーを書き込む。

    Args:
        app_settings: アプリケーション設定辞書。

    Returns:
        None

    Raises:
        OSError: TSVファイルの作成または書き込みに失敗した場合。
    """

    local_tsv_path: Path = LOCAL_TSV_PATH.with_name(
        LOCAL_TSV_PATH.name.format(table_name=app_settings["DYNAMODB_TABLE_NAME"])
    )

    if local_tsv_path.exists():
        return

    try:
        with local_tsv_path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, delimiter="\t")
            writer.writerow(TSV_COLUMNS)
    except OSError as e:
        raise OSError(f"TSVファイルの初期化に失敗しました: {local_tsv_path}") from e


def read_tsv(app_settings: dict) -> list[dict[str, str]]:
    """
    TSVファイルを読み込み、list[dict]形式で返す。

    Args:
        app_settings: アプリケーション設定辞書。

    Returns:
        list[dict[str, str]]: TSVファイルから読み込んだ記事データ。

    Raises:
        FileNotFoundError: TSVファイルが存在しない場合。
        ValueError: TSVファイルが完全に空の場合（initialize_tsvの動きと矛盾している）
        OSError: TSVファイルの読み込みに失敗した場合。
    """
    local_tsv_path: Path = LOCAL_TSV_PATH.with_name(
        LOCAL_TSV_PATH.name.format(table_name=app_settings["DYNAMODB_TABLE_NAME"])
    )
    try:
        if local_tsv_path.stat().st_size == 0:
            raise ValueError(f"TSVファイルが空です。初期化処理を確認してください: {local_tsv_path}")

        with local_tsv_path.open("r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file, delimiter="\t")
            return list(reader)
    except FileNotFoundError as e:
        raise FileNotFoundError(f"TSVファイルが見つかりません: {local_tsv_path}") from e
    except ValueError:
        raise
    except OSError as e:
        raise OSError(f"TSVファイルの読み込みに失敗しました: {local_tsv_path}") from e


def exists_article(article_id: str, app_settings: dict) -> bool:
    """
    指定した記事IDがTSVファイルに存在するか確認する。

    Args:
        article_id: 存在確認する記事ID。
        app_settings: アプリケーション設定辞書。

    Returns:
        bool: 記事IDが存在する場合はTrue、存在しない場合はFalse。

    Raises:
        FileNotFoundError: TSVファイルが存在しない場合。
        ValueError: TSVファイルが完全に空（ヘッダーも無い）の場合。
        OSError: TSVファイルの読み込みに失敗した場合。
    """
    articles: list[dict[str, str]] = read_tsv(app_settings)

    return any(article["article_id"] == article_id for article in articles)


def write_tsv(article: dict[str, str], app_settings: dict) -> None:
    """
    TSVファイルに記事データを追記する。

    Args:
        article: 保存する記事データ。
        app_settings: アプリケーション設定辞書。

    Returns:
        None

    Raises:
        OSError: TSVファイルへの書き込みに失敗した場合。
    """
    local_tsv_path: Path = LOCAL_TSV_PATH.with_name(
        LOCAL_TSV_PATH.name.format(table_name=app_settings["DYNAMODB_TABLE_NAME"])
    )

    try:
        with local_tsv_path.open("a", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(
                file,
                fieldnames=TSV_COLUMNS,
                delimiter="\t",
                extrasaction="ignore",
            )
            writer.writerow(article)
    except OSError as e:
        raise OSError(f"TSVファイルへの書き込みに失敗しました: {local_tsv_path}") from e


def save_article(article: dict[str, str], app_settings: dict) -> bool:
    """
    TSVファイルを初期化し、記事データを保存する。

    Args:
        article: 保存する記事データ。
        app_settings: アプリケーション設定辞書。

    Returns:
        None

    Raises:
        OSError: TSVファイルの初期化または書き込みに失敗した場合。
    """
    initialize_tsv(app_settings)
    write_tsv(article, app_settings)
    return True
