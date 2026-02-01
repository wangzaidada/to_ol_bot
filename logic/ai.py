"""AI分析模块 - 负责新闻AI分析和总结（修复版）"""

import json
import time
from typing import List, Dict, Optional

try:
    import requests
except ImportError:
    requests = None


DEFAULT_SYSTEM_PROMPT = """你是一个专业的财经新闻分析师。请分析以下财经新闻列表，提供：
1. 新闻摘要（每条50字以内）
2. 关键主题提取
3. 市场影响评估（简短点评）
4. 投资相关建议（如有）

请用简洁的中文回复。"""


class AIAnalyzer:
    """AI新闻分析器"""

    def __init__(
        self,
        api_key: str,
        model: str = "meta/llama-4-maverick-17b-128e-instruct",
        system_prompt: Optional[str] = None,
        stream: bool = False,
        timeout: int = 30
    ):
        self.api_key = api_key
        self.model = model
        self.system_prompt = system_prompt or DEFAULT_SYSTEM_PROMPT
        self.stream = stream
        self.timeout = timeout
        self.api_url = "https://integrate.api.nvidia.com/v1/chat/completions"

    def analyze_news(self, news_list: List[Dict]) -> str:
        """
        分析新闻列表

        :param news_list: 新闻列表
        :return: AI分析结果
        """
        if not requests:
            return "❌ requests库未安装，无法使用AI分析功能"

        if not self.api_key:
            return "❌ 未配置API密钥，无法使用AI分析功能"

        if not news_list:
            return "❌ 没有新闻可供分析"

        try:
            print("  📡 正在发送AI分析请求...")
            news_content = self._format_news_for_ai(news_list)

            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Accept": "text/event-stream" if self.stream else "application/json"
            }

            messages = [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": news_content}
            ]

            payload = {
                "model": self.model,
                "messages": messages,
                "max_tokens": 1024,
                "temperature": 0.7,
                "top_p": 1.00,
                "frequency_penalty": 0.00,
                "presence_penalty": 0.00,
                "stream": self.stream
            }

            start_time = time.time()
            print("  ⏳ 等待AI分析完成...")

            response = requests.post(
                self.api_url,
                headers=headers,
                json=payload,
                timeout=self.timeout
            )

            elapsed_time = time.time() - start_time
            print(f"  ✅ AI分析完成，耗时：{elapsed_time:.2f}秒")

            if response.status_code == 200:
                result = response.json()
                return self._parse_response(result)
            else:
                return f"❌ API请求失败，状态码：{response.status_code}\n响应内容：{response.text}"

        except requests.exceptions.Timeout:
            return f"❌ AI分析超时（{self.timeout}秒），请稍后重试"
        except requests.exceptions.ConnectionError:
            return "❌ 网络连接错误，无法连接到AI服务"
        except Exception as e:
            return f"❌ AI分析失败：{str(e)}"

    def _format_news_for_ai(self, news_list: List[Dict]) -> str:
        """将新闻列表格式化为AI可读格式"""
        formatted = "请分析以下财经新闻：\n\n"

        for i, news in enumerate(news_list, 1):
            formatted += f"{i}. {news.get('title', '')}\n"
            formatted += f"   来源：{news.get('source', '')}\n"
            formatted += f"   链接：{news.get('url', '')}\n"
            if news.get('ctime'):
                formatted += f"   时间：{news.get('ctime')}\n"
            if news.get('details'):
                formatted += f"   详情：{news.get('details').get('content', '')}\n"
            formatted += "\n"

        formatted += "\n请提供专业分析。"
        return formatted

    def _parse_response(self, result: dict) -> str:
        """解析API响应"""
        try:
            choices = result.get("choices", [])
            if choices:
                message = choices[0].get("message", {})
                return message.get("content", "分析结果为空")
            return "❌ 未能获取分析结果"
        except Exception:
            return json.dumps(result, ensure_ascii=False, indent=2)


class SimpleNewsAnalyzer:
    """简单新闻分析器（无API时使用）"""

    def analyze_news(self, news_list: List[Dict]) -> str:
        """简单分析新闻"""
        if not news_list:
            return "❌ 没有新闻可供分析"

        analysis = f"## 新闻分析报告\n\n"
        analysis += f"**共获取 {len(news_list)} 条财经新闻**\n\n"

        analysis += "### 新闻列表\n\n"
        for i, news in enumerate(news_list, 1):
            analysis += f"**{i}. {news.get('title', '无标题')}**\n"
            analysis += f"- 来源：{news.get('source', '未知')}\n"
            analysis += f"- 链接：{news.get('url', '#')}\n\n"

        analysis += "### 分析建议\n"
        analysis += "- 以上新闻涉及多个领域，建议关注宏观经济政策走向\n"
        analysis += "- 加密货币市场波动较大，投资需谨慎\n"
        analysis += "- 关注后续政策动态\n"

        return analysis


def create_ai_analyzer(config=None) -> AIAnalyzer:
    """
    创建AI分析器

    :param config: 配置对象（可选）
    :return: AIAnalyzer实例
    """
    api_key = None
    model = "meta/llama-4-maverick-17b-128e-instruct"
    system_prompt = None
    use_ai = False

    if config:
        if hasattr(config, 'ai_enabled') and config.ai_enabled:
            use_ai = True
        if hasattr(config, 'nvidia_api_key') and config.nvidia_api_key:
            api_key = config.nvidia_api_key
        if hasattr(config, 'ai_model'):
            model = config.ai_model
        if hasattr(config, 'ai_system_prompt'):
            system_prompt = config.ai_system_prompt

    if use_ai and api_key:
        return AIAnalyzer(
            api_key=api_key,
            model=model,
            system_prompt=system_prompt,
            timeout=60
        )
    else:
        return SimpleNewsAnalyzer()