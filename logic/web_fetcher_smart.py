"""智能网页获取器 - 支持多种提取方法"""

import requests
from bs4 import BeautifulSoup
from typing import Optional, Dict, List
import re
from urllib.parse import urljoin


class SmartWebFetcher:
    """智能网页获取器"""

    def __init__(self, timeout: int = 10):
        self.timeout = timeout

    def fetch_news_details(self, url: str) -> Optional[Dict]:
        """
        获取新闻详情（智能提取）

        :param url: 新闻链接
        :return: 新闻详情字典
        """
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
                "Accept-Encoding": "gzip, deflate, br",
                "Connection": "keep-alive",
                "Upgrade-Insecure-Requests": "1"
            }

            response = requests.get(url, headers=headers, timeout=self.timeout)
            response.encoding = response.apparent_encoding
            html = response.text

            soup = BeautifulSoup(html, 'html.parser')

            return self._extract_details(soup, url)

        except requests.exceptions.Timeout:
            print(f"❌ 获取网页超时：{url}")
            return None
        except requests.exceptions.ConnectionError:
            print(f"❌ 连接失败：{url}")
            return None
        except Exception as e:
            print(f"❌ 获取网页失败：{str(e)}")
            return None

    def _extract_details(self, soup: BeautifulSoup, url: str) -> Dict:
        """提取新闻详情"""
        details = {
            "url": url,
            "source": self._detect_source(url),
            "title": self._extract_title(soup),
            "content": self._extract_content(soup, url),
            "publish_time": self._extract_publish_time(soup),
            "author": self._extract_author(soup),
            "image_urls": self._extract_images(soup, url)
        }

        return details

    def _detect_source(self, url: str) -> str:
        """检测新闻来源"""
        sources = {
            "thepaper.cn": "澎湃新闻",
            "163.com": "网易新闻",
            "sina.com.cn": "新浪新闻",
            "qq.com": "腾讯新闻",
            "sohu.com": "搜狐新闻",
            "ifeng.com": "凤凰新闻",
            "toutiao.com": "今日头条",
            "jiemian.com": "界面新闻",
            "21jingji.com": "21世纪经济报道"
        }

        for domain, name in sources.items():
            if domain in url:
                return name

        return "未知来源"

    def _extract_title(self, soup: BeautifulSoup) -> str:
        """智能提取标题"""
        methods = [
            lambda: soup.select_one('body > div > main > div:nth-child(4) > div > div > div > h1'),
            lambda: soup.select_one('body > div > main > div:nth-child(4) > div > div > div > h1'),
            lambda: soup.find('h1'),
            lambda: soup.find('title'),
            lambda: soup.select_one('div.title'),
            lambda: soup.select_one('article > h1'),
            lambda: soup.select_one('h1[class*="title"]'),
            lambda: soup.select_one('h1[class*="article"]')
        ]

        for method in methods:
            try:
                element = method()
                if element:
                    text = element.get_text(strip=True)
                    if len(text) > 5:
                        return text
            except Exception:
                continue

        return "未找到标题"

    def _extract_content(self, soup: BeautifulSoup, url: str) -> str:
        """智能提取正文内容"""
        methods = [
            lambda: self._extract_by_path(soup, '/html/body/div/main/div[4]/div[1]/div[1]/div/div[2]'),
            lambda: self._extract_by_path(soup, '/html/body/div/main/div[4]/div[1]/div[1]/div/div[3]'),
            lambda: self._extract_by_path(soup, '/html/body/div/main/div[4]/div/div/div/div[2]'),
            lambda: self._extract_by_common_selectors(soup),
            lambda: self._extract_by_text_density(soup),
            lambda: self._extract_all_text(soup)
        ]

        for method in methods:
            try:
                content = method()
                if content and len(content) > 100:
                    return self._clean_content(content)
            except Exception:
                continue

        return "未找到正文内容"

    def _extract_by_path(self, soup: BeautifulSoup, path: str) -> str:
        """使用指定路径提取内容"""
        try:
            # 转换为CSS选择器
            if path.startswith('/'):
                parts = path.split('/')[1:]
                css_selector = ' > '.join(parts).replace('[', '').replace(']', '')
                content_div = soup.select_one(css_selector)
            else:
                content_div = soup.select_one(path)

            if content_div:
                p_tags = content_div.find_all('p')
                if p_tags:
                    return '\n'.join([p.get_text(strip=True) for p in p_tags if p.get_text(strip=True)])
                else:
                    return content_div.get_text(strip=True)
        except Exception:
            return ""

    def _extract_by_common_selectors(self, soup: BeautifulSoup) -> str:
        """使用常见选择器提取内容"""
        selectors = [
            "div.article-content",
            "div.content",
            "div.article-body",
            "div.post-content",
            "div.content-detail",
            "div.news-content",
            "div.text",
            "article",
            "div.main-content",
            "section.content",
            "div.article"
        ]

        for selector in selectors:
            content = soup.select_one(selector)
            if content:
                return content.get_text(strip=True)

        return ""

    def _extract_by_text_density(self, soup: BeautifulSoup) -> str:
        """按文本密度提取内容"""
        divs = soup.find_all('div')
        best_div = None
        max_density = 0

        for div in divs:
            text = div.get_text()
            density = len(text) / (len(div.get_text()) + 1)
            if density > max_density and len(text) > 200:
                max_density = density
                best_div = div

        if best_div:
            return best_div.get_text(strip=True)

        return ""

    def _extract_all_text(self, soup: BeautifulSoup) -> str:
        """提取所有文本（保底方法）"""
        text = soup.get_text(strip=True)
        return text[:2000] if len(text) > 2000 else text

    def _extract_publish_time(self, soup: BeautifulSoup) -> str:
        """提取发布时间"""
        patterns = [
            r'\d{4}[年/-]\d{1,2}[月/-]\d{1,2}日?\s*[0-2]?\d:[0-5]\d',
            r'\d{4}[年/-]\d{1,2}[月/-]\d{1,2}',
            r'[23]\d{3}[年/-]\d{1,2}月',
            r'发布时间[:：\s]*([^<\n]+)'
        ]

        for pattern in patterns:
            match = re.search(pattern, soup.get_text())
            if match:
                return match.group(0)

        return "未找到发布时间"

    def _extract_author(self, soup: BeautifulSoup) -> str:
        """提取作者"""
        patterns = [
            r'作者[:：\s]*([^<\n]+)',
            r'来源[:：\s]*([^<\n]+)',
            r'编辑[:：\s]*([^<\n]+)'
        ]

        for pattern in patterns:
            match = re.search(pattern, soup.get_text())
            if match:
                return match.group(1).strip()

        return "未找到作者"

    def _extract_images(self, soup: BeautifulSoup, url: str) -> List[str]:
        """提取图片URL"""
        try:
            img_tags = soup.find_all('img')
            images = []

            for img in img_tags:
                src = img.get("src")
                if src and not src.startswith("data:"):
                    if not src.startswith(('http://', 'https://')):
                        src = urljoin(url, src)
                    images.append(src)

            return images[:10]
        except Exception:
            return []

    def _clean_content(self, content: str) -> str:
        """清理内容"""
        content = re.sub(r'\n{3,}', '\n\n', content)
        content = re.sub(r'\s{2,}', ' ', content)
        return content.strip()


def create_smart_web_fetcher() -> SmartWebFetcher:
    """创建智能网页获取器"""
    return SmartWebFetcher()