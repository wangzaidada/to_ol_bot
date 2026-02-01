"""
网页内容获取测试脚本
"""

from logic.web_fetcher import create_web_fetcher

def test_web_fetcher():
    """测试网页获取功能"""
    print("=" * 60)
    print("🌐 网页内容获取测试")
    print("=" * 60)

    fetcher = create_web_fetcher()

    # 使用真实的新闻链接进行测试
    test_url = "https://www.thepaper.cn/newsDetail_forward_32509722"

    print(f"\n🔍 测试URL：{test_url}")
    print("\n⏳ 正在获取网页内容...")

    details = fetcher.fetch_news_details(test_url)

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

        # 保存详情
        import json
        from pathlib import Path

        output_dir = Path("output")
        output_dir.mkdir(parents=True, exist_ok=True)

        filename = f"news_details_{test_url.split('_')[-1]}.json"
        filepath = output_dir / filename

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(details, f, ensure_ascii=False, indent=2)

        print(f"✅ 详情已保存到：{filepath}")
    else:
        print("\n❌ 获取失败")

    print("\n" + "=" * 60)

if __name__ == "__main__":
    test_web_fetcher()