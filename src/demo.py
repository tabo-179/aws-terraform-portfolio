import qiita_client
import slack_message
import slack_notifier
import storage.article_processor as article_processor
import storage.dynamodb_client as dynamodb_client
import storage.tsv_client as tsv_client

# デモ用：Slackに投稿する記事数
ARTICLE_LIMIT = 3


def local_demo(app_settings, app_logger):
    app_logger.info("demo 実行")
    # max_articles_to_post = app_settings["MAX_ARTICLES_TO_POST"]

    # 1. Qiita APIから記事を取得
    articles = qiita_client.fetch_articles(app_settings)
    app_logger.info(f"Qiita記事取得件数: {len(articles)}")

    # 2. デモ用：最初のN件だけに限定
    demo_num = 1
    articles = articles[:demo_num]
    # target_articles = articles[:max_articles_to_post]
    app_logger.info(f"デモ用：最初の{demo_num}件だけに限定: {len(articles)}")

    exists_article_method = tsv_client.exists_article
    save_article_method = tsv_client.save_article
    saved_articles = article_processor.process_articles(
        articles,
        exists_article=exists_article_method,
        save_article=save_article_method,
        app_settings=app_settings,
        app_logger=app_logger,
    )
    app_logger.info(f"DBに保存した件数：{len(saved_articles)}")

    # 3. Slackメッセージを生成
    message = slack_message.create_main_message(saved_articles)

    # 4. Slackに投稿
    result = slack_notifier.send_slack_notification(
        message,
        app_settings,
        app_logger,
    )

    if result:
        app_logger.info("Slack通知成功")
    else:
        app_logger.error("Slack通知失敗")


def aws_demo(app_settings, app_logger):
    app_logger.info("demo 実行")

    # 1. Qiita APIから記事を取得
    articles = qiita_client.fetch_articles(app_settings)
    app_logger.info(f"Qiita記事取得件数: {len(articles)}")

    # 2. デモ用：最初のN件だけに限定
    demo_num = 5
    articles = articles[:demo_num]
    app_logger.info(f"デモ用：最初の{demo_num}件だけに限定: {len(articles)}")

    exists_article_method = dynamodb_client.exists_article
    save_article_method = dynamodb_client.save_article
    saved_articles = article_processor.process_articles(
        articles,
        exists_article=exists_article_method,
        save_article=save_article_method,
        app_settings=app_settings,
        app_logger=app_logger,
    )
    app_logger.info(f"DBに保存した件数：{len(saved_articles)}")

    # 3. Slackメッセージを生成
    message = slack_message.create_main_message(saved_articles)

    # 4. Slackに投稿
    result = slack_notifier.send_slack_notification(
        message,
        app_settings,
        app_logger,
    )

    if result:
        app_logger.info("Slack通知成功")
    else:
        app_logger.error("Slack通知失敗")
