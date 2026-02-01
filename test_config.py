"""
配置测试脚本
"""

from config import get_config

config = get_config()

print("=" * 60)
print("📋 系统配置测试")
print("=" * 60)

print("\n📧 邮件配置：")
print(f"  发送者邮箱：{config.sender_email}")
print(f"  接收者数量：{len(config.receivers)}")
print(f"  SMTP服务器：{config.smtp_server}:{config.smtp_port}")

print("\n📰 新闻配置：")
print(f"  聚合API Key：{config.juhe_api_key[:10]}...")
print(f"  使用Mock数据：{config.use_mock_news}")

print("\n🤖 AI配置：")
print(f"  启用AI：{config.ai_enabled}")
print(f"  NVIDIA API Key：{config.nvidia_api_key[:10]}...")
print(f"  模型：{config.ai_model}")

print("\n🚀 自动运行配置：")
print(f"  启用自动运行：{config.auto_run_enabled}")
print(f"  运行时间：{config.auto_run_time}")
print(f"  运行间隔：{config.auto_run_interval} 小时")
print(f"  启用AI：{config.auto_run_enable_ai}")
print(f"  启用邮件：{config.auto_run_enable_email}")
print(f"  启用Mock：{config.auto_run_enable_mock}")
print(f"  保存到文件：{config.auto_run_save_to_file}")

print(f"\n{'=' * 60}")
if config.auto_run_enabled:
    print("✅ 自动运行模式已启用 - 系统将直接开始自动运行")
else:
    print("❌ 自动运行模式已禁用 - 将进入交互式模式")
print(f"{'=' * 60}")