"""
增强版网页获取测试脚本
"""

import json
from datetime import datetime
from pathlib import Path

def test_enhanced_fetcher():
    """测试增强版网页获取器"""
    print("=" * 60)
    print("🔍 增强版网页获取测试")
    print("=" * 60)

    try:
        from logic.web_fetcher_enhanced import create_enhanced_web_fetcher
        print("✅ 成功导入增强版获取器")
    except ImportError as e:
        print(f"❌ 导入失败：{str(e)}")
        print("⚠️ 请确保已安装：pip install selenium chromedriver-auto-update")
        return

    fetcher = create_enhanced_web_fetcher()

    test_url = "https://www.thepaper.cn/newsDetail_forward_32509722"

    print(f"\n🔍 测试URL：{test_url}")
    print("\n⏳ 正在获取网页内容... (这可能需要几秒钟)")

    details = fetcher.fetch_news_details(test_url)

    if details:
        print("\n✅ 获取成功！")
        print("-" * 60)
        print(f"📰 标题：{details.get('title', '未找到')}")
        print(f"📡 来源：{details.get('source', '未找到')}")
        print(f"👤 作者：{details.get('author', '未找到')}")
        print(f"⏰ 时间：{details.get('publish_time', '未找到')}")
        print(f"🖼️ 图片：{len(details.get('image_urls', []))} 张")
        print(f"📝 内容：{details.get('content', '')[:300]}...")
        print("-" * 60)

        # 保存结果
        output_dir = Path("output")
        output_dir.mkdir(parents=True, exist_ok=True)

        filename = f"enhanced_news_details_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = output_dir / filename

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(details, f, ensure_ascii=False, indent=2)

        print(f"✅ 结果已保存到：{filepath}")
    else:
        print("\n❌ 获取失败")

    print("\n" + "=" * 60)

if __name__ == "__main__":
    test_enhanced_fetcher()