"""业务入口 - 邮件发送业务逻辑"""

import time
from config import get_config
from logic import create_email_sender
from logic.news import create_news_fetcher
from logic.ai import create_ai_analyzer


def send_test_email(sender, receivers):
    """发送测试邮件到所有接收者"""
    for receiver in receivers:
        sender.send(
            to_email=receiver,
            subject="测试网易邮箱发送",
            content=f"你好！这是来自网易邮箱的测试邮件，发送时间：{time.strftime('%Y-%m-%d %H:%M:%S')}",
            content_type="plain"
        )


def send_news_email(sender, receivers, news_fetcher):
    """获取新闻并发送到所有接收者"""
    print("正在获取新闻...")
    news_list = news_fetcher.fetch_latest_news(limit=5)
    print(f"获取到 {len(news_list)} 条新闻")

    if not news_list:
        print("没有获取到新闻")
        return

    html_content = news_fetcher.format_news_email_content(news_list)

    for receiver in receivers:
        sender.send(
            to_email=receiver,
            subject=f"今日新闻摘要 - {time.strftime('%Y-%m-%d')}",
            content=html_content,
            content_type="html"
        )


def test_news_fetch(news_fetcher):
    """测试新闻获取功能"""
    print("\n" + "=" * 50)
    print("测试新闻获取")
    print("=" * 50)

    print("\n正在获取新闻...")
    news_list = news_fetcher.fetch_latest_news(limit=5)

    print(f"\n获取到 {len(news_list)} 条新闻：\n")

    for i, news in enumerate(news_list, 1):
        print(f"{i}. {news.get('title', '无标题')}")
        print(f"   来源：{news.get('source', '未知')}")
        print(f"   链接：{news.get('url', '#')}")
        print()

    print("\n" + "=" * 50)
    print("邮件预览（HTML）：")
    print("=" * 50)
    html_content = news_fetcher.format_news_email_content(news_list)
    print(html_content[:500] + "..." if len(html_content) > 500 else html_content)


def test_ai_analysis(news_fetcher, ai_analyzer):
    """测试AI分析功能"""
    print("\n" + "=" * 50)
    print("AI新闻分析测试")
    print("=" * 50)

    print("\n正在获取新闻...")
    news_list = news_fetcher.fetch_latest_news(limit=5)
    print(f"获取到 {len(news_list)} 条新闻")

    if not news_list:
        print("没有新闻可供分析")
        return

    print("\n正在调用AI分析...")
    analysis_result = ai_analyzer.analyze_news(news_list)

    print("\n" + "=" * 50)
    print("AI分析结果：")
    print("=" * 50)
    print(analysis_result)


def main():
    """主函数"""
    config = get_config()
    sender = create_email_sender(config)
    news_fetcher = create_news_fetcher(config)
    ai_analyzer = create_ai_analyzer(config)

    while True:
        print("\n" + "=" * 50)
        print("新闻邮件推送系统")
        print("=" * 50)
        print("1. 发送测试邮件")
        print("2. 发送新闻邮件")
        print("3. 测试新闻获取")
        print("4. AI新闻分析")
        print("0. 退出系统")
        print("=" * 50)

        choice = input("请选择操作 (0/1/2/3/4): ").strip()

        if choice == "0":
            print("感谢使用，再见！")
            break
        elif choice == "1":
            send_test_email(sender, config.receivers)
        elif choice == "2":
            send_news_email(sender, config.receivers, news_fetcher)
        elif choice == "3":
            test_news_fetch(news_fetcher)
        elif choice == "4":
            test_ai_analysis(news_fetcher, ai_analyzer)
        else:
            print("无效选择，请重新输入")

        input("\n按回车键继续...")


if __name__ == "__main__":
    main()
