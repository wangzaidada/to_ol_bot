"""
自动运行测试脚本
"""

import time
from datetime import datetime
from config import get_config
from logic import create_email_sender
from logic.news import create_news_fetcher
from logic.ai import create_ai_analyzer

def test_auto_run():
    """测试自动运行功能"""
    print(f"\n{'=' * 60}")
    print("🚀 自动运行模式 - 单次测试")
    print(f"{'=' * 60}")

    config = get_config()

    # 初始化各个组件
    sender = create_email_sender(config)
    news_fetcher = create_news_fetcher(config)
    ai_analyzer = create_ai_analyzer(config)

    # 使用自动运行配置
    enable_ai = config.auto_run_enable_ai
    enable_email = config.auto_run_enable_email
    enable_mock = config.auto_run_enable_mock
    save_to_file = config.auto_run_save_to_file

    print(f"\n配置：AI={enable_ai}, 邮件={enable_email}, Mock={enable_mock}, 保存={save_to_file}")

    # 1. 获取新闻
    print("\n[步骤1] 获取新闻...")
    news_list = []
    try:
        news_list = news_fetcher.fetch_latest_news(limit=5)
        print(f"✅ 获取到 {len(news_list)} 条新闻")
        for i, news in enumerate(news_list, 1):
            print(f"  {i}. {news.get('title', '无标题')}")
    except Exception as e:
        print(f"❌ 获取新闻失败：{str(e)}")
        return False

    if not news_list:
        print("⚠️ 没有获取到新闻，任务终止")
        return False

    # 2. AI分析
    analysis = None
    if enable_ai:
        print("\n[步骤2] AI新闻分析...")
        try:
            analysis = ai_analyzer.analyze_news(news_list)
            print("✅ AI分析完成")
            print(f"分析预览：{analysis[:200]}...")
        except Exception as e:
            print(f"❌ AI分析失败：{str(e)}")

    # 3. 发送邮件
    if enable_email:
        print("\n[步骤3] 发送邮件...")
        try:
            # 生成邮件内容
            from datetime import datetime
            current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            html = f"""
            <html>
                <body style="font-family: Arial, sans-serif; line-height: 1.6;">
                    <h1 style="color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px;">
                        📰 今日新闻摘要（测试）
                    </h1>
                    <p style="color: #7f8c8d;">发送时间：{current_time}</p>
                    <p style="color: #7f8c8d;">新闻数量：{len(news_list)} 条</p>
            """

            # 新闻列表
            html += """<h2 style="color: #34495e; margin-top: 20px;">📑 新闻列表</h2>"""
            for i, news in enumerate(news_list, 1):
                html += f"""
                <div style="background: #f8f9fa; padding: 12px; margin: 12px 0; border-radius: 6px; border-left: 4px solid #3498db;">
                    <h3 style="margin: 0 0 8px 0; color: #2c3e50; font-size: 16px;">
                        {i}. {news.get('title', '无标题')}
                    </h3>
                    <p style="margin: 6px 0; color: #555; font-size: 13px;">🎯 来源：{news.get('source', '未知')}</p>
                </div>
                """

            # AI分析
            if analysis:
                html += """<hr style="border: 1px solid #ecf0f1; margin: 20px 0;"><h2 style="color: #34495e;">🅰️ AI分析报告</h2>"""
                html += f"""
                <div style="background: #e3f2fd; padding: 15px; border-radius: 6px; border-left: 4px solid #2196f3; font-size: 13px; color: #333; line-height: 1.8;">
                    {analysis}
                </div>
                """

            html += """
                <hr style="border: 1px solid #ecf0f1; margin: 20px 0;">
                <footer style="text-align: center; color: #95a5a6; font-size: 11px;">
                    <p>此邮件由新闻推送系统自动发送 | 测试运行</p>
                </footer>
            </body>
        </html>
        """

            # 发送邮件
            receivers = config.receivers
            success_count = 0

            for receiver in receivers:
                result = sender.send(
                    to_email=receiver,
                    subject=f"测试运行 - 今日新闻摘要 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                    content=html,
                    content_type="html"
                )

                if result:
                    print(f"✅ 邮件发送成功 - {receiver}")
                    success_count += 1
                else:
                    print(f"❌ 邮件发送失败 - {receiver}")

            print(f"\n📊 发送统计：成功 {success_count}/{len(receivers)}")
        except Exception as e:
            print(f"❌ 邮件发送失败：{str(e)}")

    # 4. 保存到文件
    if save_to_file:
        print("\n[步骤4] 保存结果到文件...")
        try:
            from pathlib import Path
            import json

            output_dir = Path("output")
            output_dir.mkdir(parents=True, exist_ok=True)

            filename = f"news_push_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            filepath = output_dir / filename

            result_data = {
                "timestamp": datetime.now().isoformat(),
                "test_run": True,
                "news_count": len(news_list),
                "news_list": news_list,
                "ai_analysis": analysis if analysis else "",
                "enable_ai": enable_ai,
                "enable_email": enable_email,
                "enable_mock": enable_mock
            }

            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(result_data, f, ensure_ascii=False, indent=2)

            print(f"✅ 结果已保存到：{filepath}")
        except Exception as e:
            print(f"❌ 保存到文件失败：{str(e)}")

    print(f"\n{'=' * 60}")
    print(f"✅ 测试完成 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'=' * 60}")
    return True

if __name__ == "__main__":
    test_auto_run()