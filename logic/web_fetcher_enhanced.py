"""增强版网页获取器 - 使用Selenium处理JavaScript渲染"""

import time
from typing import Optional, Dict, List
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service


class EnhancedWebFetcher:
    """增强版网页获取器，支持JavaScript渲染"""

    def __init__(self, timeout: int = 15, headless: bool = True):
        self.timeout = timeout
        self.headless = headless
        self.driver = None

    def _init_driver(self):
        """初始化浏览器驱动"""
        options = Options()
        
        if self.headless:
            options.add_argument('--headless')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
        
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920x1080')
        options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        options.add_argument("--disable-automation")

        try:
            # 尝试使用系统Chrome
            self.driver = webdriver.Chrome(options=options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        except Exception as e:
            print(f"⚠️ 无法使用Chrome驱动，错误：{str(e)}")
            print("⚠️ 将使用基础版本（可能无法处理JavaScript渲染）")
            return False

        return True

    def fetch_news_details(self, url: str) -> Optional[Dict]:
        """
        获取新闻详情（支持JavaScript渲染）

        :param url: 新闻链接
        :return: 新闻详情字典
        """
        if not self._init_driver():
            # 如果Selenium不可用，使用基础版本
            from logic.web_fetcher import WebContentFetcher
            fetcher = WebContentFetcher()
            return fetcher.fetch_news_details(url)

        try:
            self.driver.get(url)
            
            # 等待页面加载完成
            WebDriverWait(self.driver, self.timeout).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # 等待JavaScript执行完成
            time.sleep(2)

            return self._extract_details(url)

        except Exception as e:
            print(f"❌ 获取网页失败：{str(e)}")
            return None
        finally:
            if self.driver:
                self.driver.quit()

    def _extract_details(self, url: str) -> Dict:
        """
        提取新闻详情

        :param url: 新闻链接
        :return: 详情字典
        """
        try:
            details = {
                "url": url,
                "source": self._detect_source(url),
                "title": self._extract_title(),
                "content": self._extract_content(),
                "publish_time": self._extract_publish_time(),
                "author": self._extract_author(),
                "image_urls": self._extract_images(url)
            }

            return details

        except Exception as e:
            print(f"❌ 提取详情失败：{str(e)}")
            return {}

    def _detect_source(self, url: str) -> str:
        """根据URL检测新闻来源"""
        if "thepaper.cn" in url:
            return "澎湃新闻"
        elif "163.com" in url:
            return "网易新闻"
        elif "sina.com.cn" in url:
            return "新浪新闻"
        elif "qq.com" in url:
            return "腾讯新闻"
        elif "sohu.com" in url:
            return "搜狐新闻"
        elif "ifeng.com" in url:
            return "凤凰新闻"
        else:
            return "未知来源"

    def _extract_title(self) -> str:
        """
        提取标题（使用指定的XPath）

        :return: 标题文本
        """
        try:
            # 使用指定的XPath路径
            xpath = "/html/body/div/main/div[4]/div[1]/div[1]/div/h1"
            element = self.driver.find_element(By.XPATH, xpath)
            if element:
                return element.text.strip()
        except Exception:
            pass

        # 尝试其他方法
        try:
            element = self.driver.find_element(By.TAG_NAME, "h1")
            if element:
                return element.text.strip()
        except Exception:
            pass

        return "未找到标题"

    def _extract_content(self) -> str:
        """
        提取正文内容（使用指定的XPath）

        :return: 正文内容
        """
        try:
            # 使用指定的XPath路径
            xpath = "/html/body/div/main/div[4]/div[1]/div[1]/div/div[2]"
            content_div = self.driver.find_element(By.XPATH, xpath)
            
            if content_div:
                # 提取所有p标签
                p_tags = content_div.find_elements(By.TAG_NAME, "p")
                content_text = "\n".join([p.text.strip() for p in p_tags if p.text.strip()])
                
                if content_text:
                    return self._clean_content(content_text)
        except Exception:
            pass

        # 尝试其他方法
        try:
            content_selectors = [
                "div.article-content",
                "div.content",
                "div.article-body",
                "div.text"
            ]

            for selector in content_selectors:
                try:
                    content_div = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if content_div and content_div.text:
                        return self._clean_content(content_div.text)
                except Exception:
                    continue
        except Exception:
            pass

        return "未找到正文内容"

    def _extract_publish_time(self) -> str:
        """提取发布时间"""
        try:
            # 常见的时间选择器
            time_selectors = [
                "span.time",
                "span.publish-time",
                "div.time",
                "div.publish-time"
            ]

            for selector in time_selectors:
                try:
                    time_element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if time_element and time_element.text:
                        return time_element.text.strip()
                except Exception:
                    continue
        except Exception:
            pass

        return "未找到发布时间"

    def _extract_author(self) -> str:
        """提取作者"""
        try:
            # 常见的作者选择器
            author_selectors = [
                "span.author",
                "div.author",
                "span.reporter"
            ]

            for selector in author_selectors:
                try:
                    author_element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if author_element and author_element.text:
                        return author_element.text.strip()
                except Exception:
                    continue
        except Exception:
            pass

        return "未找到作者"

    def _extract_images(self, url: str) -> List[str]:
        """提取图片URL"""
        try:
            img_tags = self.driver.find_elements(By.TAG_NAME, "img")
            images = []

            for img in img_tags:
                src = img.get_attribute("src")
                if src and not src.startswith("data:"):
                    if src.startswith("//"):
                        src = "https:" + src
                    elif src.startswith("/"):
                        base_url = "/".join(url.split("/")[:3])
                        src = base_url + src
                    images.append(src)

            return images[:5]
        except Exception:
            return []

    def _clean_content(self, content: str) -> str:
        """清理内容"""
        import re
        content = re.sub(r'\n{3,}', '\n\n', content)
        content = re.sub(r'\s{2,}', ' ', content)
        return content.strip()


def create_enhanced_web_fetcher(config=None) -> EnhancedWebFetcher:
    """创建增强版网页获取器"""
    timeout = 15
    if config and hasattr(config, 'web_fetcher_timeout'):
        timeout = config.web_fetcher_timeout

    return EnhancedWebFetcher(timeout=timeout)