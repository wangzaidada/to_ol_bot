"""
HTML结构诊断脚本
"""

import requests
from bs4 import BeautifulSoup

def diagnose_html_structure():
    """诊断HTML结构"""
    print("=" * 60)
    print("🔍 HTML结构诊断")
    print("=" * 60)

    test_url = "https://www.thepaper.cn/newsDetail_forward_32509722"

    print(f"\n🔍 测试URL：{test_url}")
    print("\n⏳ 正在获取网页...")

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"
    }

    try:
        response = requests.get(test_url, headers=headers, timeout=10)
        response.encoding = response.apparent_encoding
        html = response.text

        soup = BeautifulSoup(html, 'html.parser')

        print("\n✅ 获取成功！开始解析...")

        print("\n" + "=" * 60)
        print("📝 尝试提取标题")
        print("-" * 60)

        # 尝试各种方法提取标题
        title_methods = [
            "body > div > main > div:nth-child(4) > div > div > div > h1",
            "h1",
            "title",
            "div.title"
        ]

        for method in title_methods:
            try:
                title = soup.select_one(method)
                if title:
                    print(f"✅ {method}: {title.get_text(strip=True)[:50]}...")
                else:
                    print(f"❌ {method}: 未找到")
            except Exception as e:
                print(f"❌ {method}: 错误 - {str(e)}")

        print("\n" + "=" * 60)
        print("📝 尝试提取正文")
        print("-" * 60)

        # 尝试各种方法提取正文
        content_methods = [
            "body > div > main > div:nth-child(4) > div > div > div > div:nth-child(2)",
            "div.article-content",
            "div.content",
            "div.article-body",
            "article",
            "div.text"
        ]

        for method in content_methods:
            try:
                content = soup.select_one(method)
                if content:
                    print(f"✅ {method}: 找到，内容长度 {len(content.get_text())} 字符")
                    print(f"   内容预览：{content.get_text(strip=True)[:100]}...")
                else:
                    print(f"❌ {method}: 未找到")
            except Exception as e:
                print(f"❌ {method}: 错误 - {str(e)}")

        # 查看完整的HTML结构
        print("\n" + "=" * 60)
        print("🏗️ HTML结构概览")
        print("-" * 60)
        print(f"页面标题：{soup.title.get_text() if soup.title else '未找到'}")
        print(f"所有h1标签数量：{len(soup.find_all('h1'))}")
        print(f"所有article标签数量：{len(soup.find_all('article'))}")
        print(f"所有div标签数量：{len(soup.find_all('div'))}")

        # 保存完整HTML以便分析
        with open("output/test_html_structure.html", "w", encoding="utf-8") as f:
            f.write(html[:2000] + "\n\n<!-- 内容太长，已截断 -->")
        
        print(f"\n✅ HTML已保存到：output/test_html_structure.html")

        print("\n" + "=" * 60)

    except Exception as e:
        print(f"\n❌ 获取失败：{str(e)}")

if __name__ == "__main__":
    diagnose_html_structure()