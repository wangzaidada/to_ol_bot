"""
每日新闻自动推送系统

功能：
1. 定时获取新闻
2. AI新闻分析
3. 自动发送邮件
4. 循环执行
"""

import time
import schedule
from datetime import datetime, timedelta
from config import get_config
from logic import create_email_sender
from logic.news import create_news_fetcher
from logic.ai import create_ai_analyzer
from logic.web_fetcher import create_web_fetcher
from utils import markdown_to_html


class NewsPushSystem:
    """新闻推送系统"""

    def __init__(self, auto_run_config=None):
        self.config = get_config()
        self.sender = create_email_sender(self.config)
        self.news_fetcher = create_news_fetcher(self.config)
        self.ai_analyzer = create_ai_analyzer(self.config)
        self.web_fetcher = create_web_fetcher(self.config)

        if auto_run_config:
            self.enable_ai = auto_run_config.get("enable_ai", True)
            self.enable_email = auto_run_config.get("enable_email", True)
            self.enable_mock = auto_run_config.get("enable_mock_news", True)
            self.run_interval = auto_run_config.get("run_interval_hours", 1)
            self.save_to_file = auto_run_config.get("save_to_file", True)
            self.fetch_details = auto_run_config.get("fetch_details", False)
        else:
            self.enable_ai = self.config.ai_enabled
            self.enable_email = True
            self.enable_mock = self.config.use_mock_news
            self.run_interval = 1  # 小时
            self.save_to_file = True
            self.fetch_details = False

    def run_daily_task(self):
        """执行每日任务"""
        print(f"\n{'=' * 60}")
        print(f"开始执行每日任务 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'=' * 60}")

        # 1. 获取新闻
        print("\n[步骤1] 获取新闻...")
        news_list = self._fetch_news()

        if not news_list:
            print("⚠️ 没有获取到新闻，任务终止")
            return

        # 1.5 获取新闻详情（如果启用）
        if self.fetch_details:
            print("\n[步骤1.5] 获取新闻详情...")
            news_list = self._fetch_news_details(news_list)

        # 2. AI分析
        if self.enable_ai:
            print("\n[步骤2] AI新闻分析...")
            analysis = self._analyze_news(news_list)
        else:
            analysis = None
            print("\n[步骤2] AI分析已禁用")

        # 3. 发送邮件
        if self.enable_email:
            print("\n[步骤3] 发送邮件...")
            self._send_email(news_list, analysis)
        else:
            print("\n[步骤3] 邮件发送已禁用")

        # 4. 保存结果到文件
        if self.save_to_file:
            print("\n[步骤4] 保存结果到文件...")
            self._save_to_file(news_list, analysis)
        else:
            print("\n[步骤4] 保存到文件已禁用")

        print(f"\n{'=' * 60}")
        print(f"每日任务完成 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"下一次执行时间：{datetime.now() + timedelta(hours=self.run_interval)}")
        print(f"{'=' * 60}")

    def _fetch_news(self):
        """获取新闻"""
        try:
            news_list = self.news_fetcher.fetch_latest_news(limit=5)
            print(f"✅ 获取到 {len(news_list)} 条新闻")

            for i, news in enumerate(news_list, 1):
                print(f"  {i}. {news.get('title', '无标题')}")

            return news_list
        except Exception as e:
            print(f"❌ 获取新闻失败：{str(e)}")
            return []

    def _fetch_news_details(self, news_list):
        """获取新闻详情"""
        try:
            fetched_count = 0

            for i, news in enumerate(news_list):
                url = news.get("url")
                if not url:
                    continue

                print(f"  [{i+1}/{len(news_list)}] 获取详情：{news.get('title', '')[:30]}...")
                details = self.web_fetcher.fetch_news_details(url)

                if details:
                    news["details"] = details
                    fetched_count += 1

            print(f"✅ 获取详情完成，成功 {fetched_count}/{len(news_list)} 条")
            return news_list

        except Exception as e:
            print(f"❌ 获取新闻详情失败：{str(e)}")
            return news_list

    def _analyze_news(self, news_list):
        """AI分析新闻"""
        try:
            analysis = self.ai_analyzer.analyze_news(news_list)
            print(f"✅ AI分析完成")
            print(f"分析内容预览：{analysis[:200]}...")
            return analysis
        except Exception as e:
            print(f"❌ AI分析失败：{str(e)}")
            return None

    def _send_email(self, news_list, analysis):
        """发送邮件"""
        try:
            receivers = self.config.receivers

            # 生成HTML邮件内容
            html_content = self._build_email_content(news_list, analysis)

            # 发送到所有接收者
            success_count = 0
            fail_count = 0

            for receiver in receivers:
                result = self.sender.send(
                    to_email=receiver,
                    subject=f"今日新闻摘要 - {datetime.now().strftime('%Y-%m-%d')}",
                    content=html_content,
                    content_type="html"
                )

                if result:
                    print(f"✅ 邮件发送成功 - {receiver}")
                    success_count += 1
                else:
                    print(f"❌ 邮件发送失败 - {receiver}")
                    fail_count += 1

            print(f"\n📊 发送统计：成功 {success_count} / 失败 {fail_count}")
            return True

        except Exception as e:
            print(f"❌ 邮件发送失败：{str(e)}")
            return False

    def _build_email_content(self, news_list, analysis):
        """构建邮件内容"""
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        html = f"""
        <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6;">
                <h1 style="color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px;">
                    📰 今日新闻摘要
                </h1>

                <p style="color: #7f8c8d;">发送时间：{current_time}</p>
                <p style="color: #7f8c8d;">新闻数量：{len(news_list)} 条</p>
                <p style="color: #7f8c8d;">{'🅰️ AI分析：已启用' if analysis else '🅰️ AI分析：未启用'}</p>

                <hr style="border: 1px solid #ecf0f1; margin: 20px 0;">
        """
         # AI分析
        if analysis:
            html += """
                <hr style="border: 1px solid #ecf0f1; margin: 30px 0;">
                <h2 style="color: #34495e; margin-top: 30px;">🅰️ AI分析报告</h2>
            """
            analysis_html = markdown_to_html(analysis)
            html += f"""
                <div style="background: #e3f2fd; padding: 20px; border-radius: 8px; border-left: 4px solid #2196f3; font-size: 14px; color: #333; line-height: 1.8;">
                    {analysis_html}
                </div>
            """
        else:
            html += """
                <hr style="border: 1px solid #ecf0f1; margin: 30px 0;">
                <h2 style="color: #34495e; margin-top: 30px;">🅰️ AI分析</h2>
                <p style="color: #95a5a6; padding: 20px; background: #f8f9fa; border-radius: 8px;">
                    AI分析功能已禁用。如需启用，请配置NVIDIA API Key并设置 ai.enabled: true。
                </p>
            """

        html += """
                <h2 style="color: #34495e; margin-top: 30px;">📑 新闻列表</h2>
        """

        for i, news in enumerate(news_list, 1):
            html += f"""
                <div style="background: #f8f9fa; padding: 15px; margin: 15px 0; border-radius: 8px; border-left: 4px solid #3498db;">
                    <h3 style="margin: 0 0 10px 0; color: #2c3e50; font-size: 18px;">
                        {i}. {news.get('title', '无标题')}
                    </h3>
                    <p style="margin: 8px 0; color: #555;">🎯 来源：{news.get('source', '未知')}</p>
                    <p style="margin: 8px 0; color: #555;">
                        🔗 <a href="{news.get('url', '#')}" style="color: #3498db; text-decoration: none; font-weight: bold; transition: color 0.3s;" onmouseover="this.style.color='#2980b9'" onmouseout="this.style.color='#3498db'">查看原文</a>
                    </p>
                </div>
            """

        html += """
                <hr style="border: 1px solid #ecf0f1; margin: 30px 0;">
                <footer style="text-align: center; color: #95a5a6; font-size: 12px; margin-top: 30px;">
                    <p>此邮件由新闻推送系统自动发送 | 如有问题请联系管理员</p>
                </footer>
            </body>
        </html>
        """

        return html

    def _save_to_file(self, news_list, analysis):
        """保存结果到文件"""
        try:
            import os
            from datetime import datetime
            from pathlib import Path
            import json

            # 创建输出目录
            output_dir = Path("output")
            output_dir.mkdir(parents=True, exist_ok=True)

            # 生成文件名
            filename = f"news_push_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            filepath = output_dir / filename

            # 构建结果数据
            result_data = {
                "timestamp": datetime.now().isoformat(),
                "news_count": len(news_list),
                "news_list": news_list,
                "ai_analysis": analysis if analysis else "",
                "enable_ai": self.enable_ai,
                "enable_email": self.enable_email,
                "enable_mock": self.enable_mock
            }

            # 保存到文件
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(result_data, f, ensure_ascii=False, indent=2)

            print(f"✅ 结果已保存到：{filepath}")
            return True

        except Exception as e:
            print(f"❌ 保存到文件失败：{str(e)}")
            return False

    def start_auto_run(self, run_time="09:00"):
        """启动自动运行 - 每天固定时间执行"""
        import schedule
        
        print(f"\n{'=' * 60}")
        print("新闻推送系统 - 自动运行模式")
        print(f"{'=' * 60}")
        print(f"执行时间：每天 {run_time}")
        print(f"启用AI：{'✅ 是' if self.enable_ai else '❌ 否'}")
        print(f"发送邮件：{'✅ 是' if self.enable_email else '❌ 否'}")
        print(f"使用Mock：{'✅ 是' if self.enable_mock else '❌ 否'}")
        print(f"获取详情：{'✅ 是' if self.fetch_details else '❌ 否'}")
        print(f"接收者：{len(self.config.receivers)} 人")
        print(f"{'=' * 60}")
        print("\n系统运行中，按 Ctrl+C 退出...\n")

        # 设置定时任务
        schedule.every().day.at(run_time).do(self.run_daily_task)

        print(f"⏰ 定时任务已设置：每天 {run_time} 执行")
        print("� 立即执行一次...\n")

        # 立即执行一次
        self.run_daily_task()

        print("⏰ 立即执行完成，现在等待定时执行...\n")

        try:
            while True:
                schedule.run_pending()
                time.sleep(60)
        except KeyboardInterrupt:
            print("\n👋 系统已停止")


def interactive_mode(system):
    """交互式模式"""
    print(f"\n{'=' * 60}")
    print("新闻推送系统 - 交互式模式")
    print(f"{'=' * 60}")

    while True:
        print("\n" + "=" * 50)
        print("1. 立即执行每日任务")
        print("2. 测试新闻获取")
        print("3. 测试AI分析")
        print("4. 测试邮件发送")
        print("5. 显示系统配置")
        print("6. 切换AI分析开关")
        print("7. 切换邮件发送开关")
        print("8. 切换Mock数据开关")
        print("0. 退出")
        print("=" * 50)

        choice = input("请选择操作 (0-8): ").strip()

        if choice == "0":
            print("👋 再见")
            break
        elif choice == "1":
            system.run_daily_task()
        elif choice == "2":
            news_list = system._fetch_news()
            input("\n按回车键继续...")
        elif choice == "3":
            news_list = system._fetch_news()
            if news_list:
                analysis = system._analyze_news(news_list)
                if analysis:
                    print(f"\n🅰️ AI分析结果：\n{analysis}")
        elif choice == "4":
            news_list = system._fetch_news()
            if news_list:
                system._send_email(news_list, None)
        elif choice == "5":
            print(f"\n{'=' * 40}")
            print("📋 系统配置")
            print(f"{'=' * 40}")
            print(f"发送者邮箱：{system.config.sender_email}")
            print(f"接收者数量：{len(system.config.receivers)}")
            print(f"接收者列表：{', '.join(system.config.receivers)}")
            print(f"SMTP服务器：{system.config.smtp_server}:{system.config.smtp_port}")
            print(f"启用AI分析：{'✅ 是' if system.config.ai_enabled else '❌ 否'}")
            print(f"NVIDIA API Key：{system.config.nvidia_api_key[:10]}..." if system.config.nvidia_api_key else "❌ 未配置")
            print(f"AI模型：{system.config.ai_model}")
            print(f"使用Mock数据：{'✅ 是' if system.config.use_mock_news else '❌ 否'}")
            print(f"新闻API Key：{system.config.juhe_api_key[:10]}..." if system.config.juhe_api_key else "❌ 未配置")
            print(f"{'=' * 40}")
        elif choice == "6":
            system.enable_ai = not system.enable_ai
            print(f"✅ AI分析已{'启用' if system.enable_ai else '禁用'}")
        elif choice == "7":
            system.enable_email = not system.enable_email
            print(f"✅ 邮件发送已{'启用' if system.enable_email else '禁用'}")
        elif choice == "8":
            # 需要修改配置文件
            print("⚠️ Mock数据开关需要重启系统才能生效")
        else:
            print("❌ 无效选择")

        input("\n按回车键继续...")


def main():
    """主函数"""
    config = get_config()

    if config.auto_run_enabled:
        print(f"\n{'=' * 60}")
        print("🚀 新闻推送系统 - 自动运行模式")
        print(f"{'=' * 60}")
        print(f"运行时间：{config.auto_run_time}")
        print(f"运行间隔：{config.auto_run_interval} 小时")
        print(f"{'=' * 60}")

        system = NewsPushSystem(config.auto_run_config)
        system.start_auto_run(config.auto_run_time)
    else:
        print(f"\n{'=' * 60}")
        print("欢迎使用新闻推送系统")
        print(f"{'=' * 60}")
        print("1. 交互式模式（推荐）")
        print("2. 自动运行模式")
        print(f"{'=' * 60}")

        mode = input("请选择运行模式 (1/2): ").strip()

        if mode == "1":
            system = NewsPushSystem()
            interactive_mode(system)
        elif mode == "2":
            run_time = input("请输入每日执行时间 (格式 HH:MM, 默认 09:00): ").strip() or "09:00"
            system = NewsPushSystem()
            system.start_auto_run(run_time)
        else:
            print("❌ 无效选择")


if __name__ == "__main__":
    main()
