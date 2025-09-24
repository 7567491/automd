import markdown
from pathlib import Path

class ContentConverter:
    """内容转换器简化版，仅支持Markdown转HTML"""

    def __init__(self):
        """初始化转换器"""
        from src.utils.logger import setup_logger
        self.logger = setup_logger('content_converter')

    def convert_to_wechat(self, content: str, filepath: str, wechat_client=None) -> str:
        """将内容转换为微信公众号格式

        Args:
            content: 文件内容
            filepath: 文件路径（不支持URL）
            wechat_client: 微信API客户端（简化版不使用）

        Returns:
            微信公众号格式的HTML内容

        Raises:
            ValueError: 不支持的文件类型或URL
        """
        if not content or not content.strip():
            return ""

        # 检查是否为URL（不支持）
        if self._is_url(filepath):
            raise ValueError(f"不支持的文件类型: {filepath}")

        file_type = self._detect_file_type(filepath)

        if file_type == "markdown":
            return self.markdown_to_wechat(content)
        else:
            raise ValueError(f"不支持的文件类型: {filepath}")

    def markdown_to_wechat(self, content: str, source_dir: str = None, wechat_client=None) -> str:
        """将Markdown转换为HTML

        Args:
            content: Markdown内容
            source_dir: 源文件目录（简化版不使用）
            wechat_client: 微信API客户端（简化版不使用）

        Returns:
            HTML格式内容
        """
        if not content or not content.strip():
            return ""

        # 使用标准markdown库转换
        md = markdown.Markdown(
            extensions=['codehilite', 'tables', 'fenced_code'],
            extension_configs={
                'codehilite': {
                    'css_class': 'highlight'
                }
            }
        )

        html_content = md.convert(content)
        return html_content

    def _detect_file_type(self, filepath: str) -> str:
        """检测文件类型

        Args:
            filepath: 文件路径

        Returns:
            文件类型
        """
        file_ext = Path(filepath).suffix.lower()

        if file_ext in ['.md', '.markdown']:
            return "markdown"
        else:
            return "unknown"

    def _is_url(self, path: str) -> bool:
        """检查是否为URL"""
        return path.startswith(('http://', 'https://'))