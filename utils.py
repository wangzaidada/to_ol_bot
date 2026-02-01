"""工具模块 - 提供辅助功能"""

import json
import logging
from pathlib import Path
from datetime import datetime


def setup_logging(log_file: str = "news_push.log", level: str = "INFO"):
    """设置日志"""
    log_levels = {
        "DEBUG": logging.DEBUG,
        "INFO": logging.INFO,
        "WARNING": logging.WARNING,
        "ERROR": logging.ERROR
    }

    logging.basicConfig(
        level=log_levels.get(level.upper(), logging.INFO),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )

    return logging.getLogger(__name__)


class ConfigManager:
    """配置管理器"""

    @staticmethod
    def read_config(config_path: str = "config/config.json") -> dict:
        """读取配置文件"""
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"读取配置文件失败：{e}")
            return {}

    @staticmethod
    def write_config(config: dict, config_path: str = "config/config.json") -> bool:
        """写入配置文件"""
        try:
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"写入配置文件失败：{e}")
            return False

    @staticmethod
    def update_config(key_path: str, value, config_path: str = "config/config.json") -> bool:
        """更新配置"""
        config = ConfigManager.read_config(config_path)
        keys = key_path.split('.')
        current = config

        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]

        current[keys[-1]] = value

        return ConfigManager.write_config(config, config_path)


def format_datetime(dt: datetime) -> str:
    """格式化日期时间"""
    return dt.strftime('%Y-%m-%d %H:%M:%S')


def get_current_time_str() -> str:
    """获取当前时间字符串"""
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def get_output_folder(folder_name: str = "output") -> str:
    """确保输出目录存在"""
    output_path = Path(__file__).parent / folder_name
    output_path.mkdir(parents=True, exist_ok=True)
    return str(output_path)


def save_news_to_file(news_list: list, filename: str = None) -> bool:
    """保存新闻到文件"""
    try:
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"news_{timestamp}.json"

        output_path = get_output_folder("output")
        file_path = Path(output_path) / filename

        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(news_list, f, indent=4, ensure_ascii=False)

        print(f"✅ 新闻已保存到：{file_path}")
        return True

    except Exception as e:
        print(f"❌ 保存新闻失败：{e}")
        return False


def save_analysis_to_file(analysis: str, filename: str = None) -> bool:
    """保存分析到文件"""
    try:
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"analysis_{timestamp}.txt"

        output_path = get_output_folder("output")
        file_path = Path(output_path) / filename

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(analysis)

        print(f"✅ 分析已保存到：{file_path}")
        return True

    except Exception as e:
        print(f"❌ 保存分析失败：{e}")
        return False


def markdown_to_html(md_content: str) -> str:
    """
    将Markdown内容转换为HTML

    :param md_content: Markdown格式的内容
    :return: HTML格式的内容
    """
    if not md_content:
        return ""

    # 预处理：修复Markdown格式
    md_content = _preprocess_markdown(md_content)

    try:
        import markdown
        return markdown.markdown(md_content, extensions=['extra', 'codehilite', 'tables'])
    except ImportError:
        print("⚠️ markdown模块未安装，使用简单转换")
        return _simple_markdown_to_html(md_content)


def _preprocess_markdown(md_content: str) -> str:
    """
    预处理Markdown内容，修复格式问题

    :param md_content: 原始Markdown内容
    :return: 预处理后的Markdown内容
    """
    import re

    # 1. 在标题前添加换行符（更精确匹配）
    md_content = re.sub(r'(?<!\n)(###\s+\d+\.\s+\w+)', r'\n\1', md_content)
    md_content = re.sub(r'(?<!\n)(####\s+\w+)', r'\n\1', md_content)

    # 2. 确保标题内容正确
    md_content = re.sub(r'(###\s+\d+\.)\s+', r'\1 ', md_content)

    # 3. 在列表前添加换行符（只匹配真正的列表项）
    md_content = re.sub(r'(?<!\n)(^\s*\d+\.\s+)', r'\n\1', md_content)

    # 4. 在分隔符前添加换行符（如 * 作为列表项）
    md_content = re.sub(r'(?<!\n)(\s*\*\s+)', r'\n\1', md_content)

    # 5. 移除多余的连续换行符
    md_content = re.sub(r'\n{3,}', r'\n\n', md_content)

    # 6. 确保中文标点符号前有空格
    md_content = re.sub(r'([\u4e00-\u9fff])([，。！？；：、])', r'\1 \2', md_content)

    return md_content.strip()


def _simple_markdown_to_html(md_content: str) -> str:
    """
    简单的Markdown接HTML（不依赖外部库）

    :param md_content: Markdown格式的内容
    :return: HTML格式的内容
    """
    html = md_content

    # 标题转换
    html = html.replace('# ', '<h1>').replace('# ', '</h1>')
    html = html.replace('## ', '<h2>').replace('## ', '</h2>')
    html = html.replace('### ', '<h3>').replace('### ', '</h3>')

    # 粗体转换
    html = html.replace('**', '<strong>').replace('**', '</strong>')

    # 斜体转换
    html = html.replace('*', '<em>').replace('*', '</em>')

    # 列表转换
    html = html.replace('* ', '<li>').replace('* ', '</li>')
    html = html.replace('- ', '<li>').replace('- ', '</li>')

    # 代码块转换
    html = html.replace('```', '<pre><code>').replace('```', '</code></pre>')

    # 行内代码转换
    html = html.replace('`', '<code>').replace('`', '</code>')

    # 链接转换（简单处理）
    import re
    html = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', html)

    # 换行转换
    html = html.replace('\n', '<br>')

    return html
