"""配置模块 - 负责读取和管理应用配置"""

import json
from pathlib import Path


class Config:
    """配置管理类"""

    _instance = None
    _config_path = Path(__file__).parent / "config.json"

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load_config()
        return cls._instance

    def _load_config(self):
        """加载配置文件"""
        with open(self._config_path, "r", encoding="utf-8") as f:
            self._config = json.load(f)

    @property
    def sender_email(self) -> str:
        """发件人邮箱"""
        return self._config["email"]["sender"]["email"]

    @property
    def sender_auth_code(self) -> str:
        """发件人授权码"""
        return self._config["email"]["sender"]["auth_code"]

    @property
    def receiver_email(self) -> str:
        """收件人邮箱（单个）"""
        return self._config["email"]["receivers"][0]

    @property
    def receivers(self) -> list:
        """收件人邮箱列表"""
        return self._config["email"]["receivers"]

    @property
    def smtp_server(self) -> str:
        """SMTP服务器地址"""
        return self._config["email"]["smtp"]["server"]

    @property
    def smtp_port(self) -> int:
        """SMTP端口"""
        return self._config["email"]["smtp"]["port"]

    @property
    def display_name(self) -> str:
        """发件人显示名称"""
        return self._config["email"]["display_name"]

    @property
    def news_api_key(self) -> str:
        """新闻API密钥"""
        return self._config["news"].get("api_key", "")

    @property
    def juhe_api_key(self) -> str:
        """聚合新闻API密钥"""
        return self._config["news"].get("juhe_api_key", "")

    @property
    def use_mock_news(self) -> bool:
        """是否使用Mock数据"""
        return self._config["news"].get("use_mock_news", False)

    @property
    def news_default_category(self) -> str:
        """新闻默认分类"""
        return self._config["news"].get("default_category", "general")

    @property
    def news_max_count(self) -> int:
        """新闻最大数量"""
        return self._config["news"].get("max_news_count", 5)

    @property
    def ai_enabled(self) -> bool:
        """是否启用AI分析"""
        return self._config.get("ai", {}).get("enabled", False)

    @property
    def nvidia_api_key(self) -> str:
        """NVIDIA API密钥"""
        return self._config.get("ai", {}).get("nvidia_api_key", "")

    @property
    def ai_model(self) -> str:
        """AI模型名称"""
        return self._config.get("ai", {}).get("model", "meta/llama-4-maverick-17b-128e-instruct")

    @property
    def ai_system_prompt(self) -> str:
        """AI系统提示词"""
        return self._config.get("ai", {}).get("system_prompt", "")

    @property
    def auto_run_enabled(self) -> bool:
        """是否启用自动运行"""
        return self._config.get("auto_run", {}).get("enabled", False)

    @property
    def auto_run_time(self) -> str:
        """自动运行时间"""
        return self._config.get("auto_run", {}).get("run_time", "09:00")

    @property
    def auto_run_interval(self) -> int:
        """自动运行间隔（小时）"""
        return self._config.get("auto_run", {}).get("run_interval_hours", 1)

    @property
    def auto_run_enable_ai(self) -> bool:
        """自动运行时是否启用AI分析"""
        return self._config.get("auto_run", {}).get("enable_ai", True)

    @property
    def auto_run_enable_email(self) -> bool:
        """自动运行时是否启用邮件发送"""
        return self._config.get("auto_run", {}).get("enable_email", True)

    @property
    def auto_run_enable_mock(self) -> bool:
        """自动运行时是否使用Mock数据"""
        return self._config.get("auto_run", {}).get("enable_mock_news", True)

    @property
    def auto_run_save_to_file(self) -> bool:
        """自动运行时是否保存到文件"""
        return self._config.get("auto_run", {}).get("save_to_file", True)

    @property
    def auto_run_fetch_details(self) -> bool:
        """自动运行时是否获取新闻详情"""
        return self._config.get("auto_run", {}).get("fetch_details", False)

    @property
    def auto_run_log_level(self) -> str:
        """自动运行日志级别"""
        return self._config.get("auto_run", {}).get("log_level", "INFO")

    @property
    def auto_run_config(self) -> dict:
        """获取完整的自动运行配置"""
        return self._config.get("auto_run", {})


def get_config() -> Config:
    """获取配置单例"""
    return Config()
