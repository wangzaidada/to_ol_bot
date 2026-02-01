"""新闻获取模块 - 负责从网络获取新闻资讯"""

import json
import urllib.request
import urllib.error
from datetime import datetime
from typing import List, Dict, Optional

try:
    import requests
except ImportError:
    requests = None

from mock import MOCK_NEWS_LIST


class NewsFetcher:
    """新闻获取器"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key

    def fetch_latest_news(self, category: str = "general", limit: int = 5) -> List[Dict]:
        """
        获取最新新闻

        :param category: 新闻分类
        :param limit: 获取数量
        :return: 新闻列表
        """
        pass

    def fetch_tech_news(self, limit: int = 5) -> List[Dict]:
        """获取科技新闻"""
        return self.fetch_latest_news(category="technology", limit=limit)

    def format_news_email_content(self, news_list: List[Dict]) -> str:
        """
        将新闻列表格式化为邮件内容

        :param news_list: 新闻列表
        :return: HTML格式的邮件内容
        """
        if not news_list:
            return "<p>暂无新闻</p>"

        html = f"""
        <html>
            <body>
                <h2>今日新闻摘要</h2>
                <p>获取时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                <hr>
        """

        for i, news in enumerate(news_list, 1):
            html += f"""
                <div style="margin-bottom: 20px;">
                    <h3>{i}. {news.get('title', '无标题')}</h3>
                    <p>{news.get('description', news.get('source', ''))}</p>
                    <p>来源：{news.get('source', '未知')} |
                       <a href="{news.get('url', '#')}">查看原文</a></p>
                </div>
            """

        html += """
            </body>
        </html>
        """

        return html


class JuheNewsFetcher(NewsFetcher):
    """聚合新闻API获取器"""

    def __init__(self, api_key: str, num: int = 50):
        super().__init__(api_key=api_key)
        self.api_url = "http://apis.juhe.cn/fapigx/caijing/query"
        self.num = num

    def fetch_latest_news(self, category: str = "general", limit: int = 5) -> List[Dict]:
        """
        从聚合API获取财经新闻

        :param category: 新闻分类（暂未使用）
        :param limit: 获取数量
        :return: 新闻列表
        """
        if not requests:
            print("requests库未安装，无法使用API获取新闻")
            return []

        try:
            params = {
                'key': self.api_key,
                'num': str(self.num),
                'page': '1'
            }

            response = requests.get(self.api_url, params=params)

            if response.status_code == 200:
                result = response.json()

                if result.get('error_code') == 0:
                    news_list = result.get('result', {}).get('newslist', [])
                    return self._convert_news_format(news_list[:limit])
                else:
                    print(f"API返回错误：{result.get('reason')}")
                    return []
            else:
                print(f"网络请求失败，状态码：{response.status_code}")
                return []

        except Exception as e:
            print(f"获取新闻失败：{str(e)}")
            return []

    def _convert_news_format(self, news_list: List[Dict]) -> List[Dict]:
        """
        转换新闻格式以匹配标准格式

        :param news_list: 原始新闻列表
        :return: 转换后的新闻列表
        """
        converted = []
        for news in news_list:
            converted.append({
                'title': news.get('title', ''),
                'description': '',
                'source': news.get('source', ''),
                'url': news.get('url', ''),
                'ctime': news.get('ctime', '')
            })
        return converted


class SimulatedNewsFetcher(NewsFetcher):
    """模拟新闻获取器（用于测试）- 旧版示例数据"""

    def __init__(self):
        super().__init__()
        self.sample_news = [
            {
                "title": "人工智能技术快速发展",
                "description": "随着深度学习技术的不断突破，人工智能在各个领域的应用越来越广泛。",
                "source": "科技日报",
                "url": "https://example.com/news1"
            },
            {
                "title": "新能源产业迎来新机遇",
                "description": "全球能源转型加速推进，新能源汽车和储能技术成为投资热点。",
                "source": "经济观察报",
                "url": "https://example.com/news2"
            },
            {
                "title": "5G网络建设加速",
                "description": "国内5G基站建设稳步推进，更多城市将实现5G网络覆盖。",
                "source": "人民邮电报",
                "url": "https://example.com/news3"
            }
        ]

    def fetch_latest_news(self, category: str = "general", limit: int = 5) -> List[Dict]:
        """获取模拟新闻数据"""
        return self.sample_news[:limit]


class MockDataNewsFetcher(NewsFetcher):
    """使用保存的Mock数据的新闻获取器"""

    def __init__(self):
        super().__init__()

    def fetch_latest_news(self, category: str = "general", limit: int = 5) -> List[Dict]:
        """获取保存的Mock新闻数据"""
        return MOCK_NEWS_LIST[:limit]


def create_news_fetcher(config=None) -> NewsFetcher:
    """
    创建新闻获取器

    :param config: 配置对象（可选）
    :return: NewsFetcher实例
    """
    use_mock = False
    api_key = None
    num = 10

    if config:
        if hasattr(config, 'use_mock_news') and config.use_mock_news:
            use_mock = True
        if hasattr(config, 'juhe_api_key'):
            api_key = config.juhe_api_key
        if hasattr(config, 'news_max_count'):
            num = config.news_max_count

    if use_mock:
        return MockDataNewsFetcher()
    elif api_key:
        return JuheNewsFetcher(api_key=api_key, num=num)
    else:
        return SimulatedNewsFetcher()
