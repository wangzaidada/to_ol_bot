"""
新闻详情获取测试脚本
"""

from logic.web_fetcher import create_web_fetcher
from config import get_config
import json

def test_news_details():
    """测试新闻详情获取"""
    print("=" * 60)
    print("🔍 新闻详情获取完整测试")
    print("=" * 60)

    fetcher = create_web_fetcher()

    # 使用真实的新闻链接进行测试
    test_urls = [
        "https://www.thepaper.cn/newsDetail_forward_32509722",
        "https://www.thepaper.cn/newsDetail_forward_32510369"
    ]

    all_details = []

    for url in test_urls:
        print(f"\n🔍 测试URL：{url}")
        print("\n⏳ 正在获取网页内容...")

        details = fetcher.fetch_news_details(url)

        if details:
            print("\n✅ 获取成功！")
            print("-" * 60)
            print(f"📰 标题：{details.get('title', '未找到')}")
            print(f"📡 来源：{details.get('source', '未找到')}")
            print(f"👤 作者：{details.get('author', '未找到')}")
            print(f"⏰ 时间：{details.get('publish_time', '未找到')}")
            print(f"🖼️ 图片：{len(details.get('image_urls', []))} 张")
            print(f"📝 内容：{details.get('content', '')[:200]}...")
            print("-" * 60)
            all_details.append(details)
        else:
            print("\n❌ 获取失败")

    # 保存详情
    import json
    from pathlib import Path

    output_dir = Path("output")
    output_dir.mkdir(parents=True, exist_ok=True)

    filename = f"news_details_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    filepath = output_dir / filename

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(all_details, f, ensure_ascii=False, indent=2)

    print(f"\n✅ 所有详情已保存到：{filepath}")

    print("\n" + "=" * 60)

if __name__ == "__main__":
    from datetime import datetime
    test_news_details()