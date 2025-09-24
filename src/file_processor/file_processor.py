import os
from pathlib import Path
from typing import Optional

class FileProcessor:
    """文件处理器，简化版 - 仅支持Markdown文件"""

    SUPPORTED_EXTENSIONS = {
        'markdown': ['.md', '.markdown'],
    }

    def detect_file_type(self, filepath: str) -> str:
        """自动检测文件类型

        Args:
            filepath: 文件路径

        Returns:
            文件类型: 'markdown' 或 'unsupported'
        """
        file_ext = Path(filepath).suffix.lower()
        for file_type, extensions in self.SUPPORTED_EXTENSIONS.items():
            if file_ext in extensions:
                return file_type

        return "unsupported"

    def read_file(self, filepath: str) -> str:
        """读取文件内容

        Args:
            filepath: 文件路径

        Returns:
            文件内容

        Raises:
            FileNotFoundError: 文件不存在
            ValueError: 不支持的文件类型
        """
        # 检查文件是否存在
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"文件不存在: {filepath}")

        # 检查文件类型
        file_type = self.detect_file_type(filepath)
        if file_type == "unsupported":
            raise ValueError(f"不支持的文件类型: {filepath}")

        try:
            # 优先尝试UTF-8编码
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            return content
        except UnicodeDecodeError:
            # 回退到GBK编码
            try:
                with open(filepath, 'r', encoding='gbk') as f:
                    content = f.read()
                return content
            except UnicodeDecodeError:
                raise ValueError(f"无法读取文件编码: {filepath}")

    def validate_file(self, content: str, file_type: str) -> bool:
        """验证文件内容合法性

        Args:
            content: 文件内容
            file_type: 文件类型

        Returns:
            是否有效
        """
        if not content or not content.strip():
            return False

        if file_type == "markdown":
            return self._validate_markdown(content)

        # 不支持的文件类型返回False
        return False

    def _validate_markdown(self, content: str) -> bool:
        """验证Markdown内容"""
        # 基本验证：有内容即可
        return len(content.strip()) > 0

    def extract_title(self, content: str, filepath: str) -> str:
        """提取文章标题

        Args:
            content: 文件内容
            filepath: 文件路径

        Returns:
            文章标题
        """
        file_type = self.detect_file_type(filepath)

        title = None
        if file_type == "markdown":
            title = self._extract_title_from_markdown(content)

        # 如果没有提取到标题，使用文件名
        if not title:
            title = self.extract_title_from_filename(filepath)

        return title

    def _extract_title_from_markdown(self, content: str) -> Optional[str]:
        """从Markdown内容提取标题"""
        lines = content.split('\n')
        for line in lines:
            line = line.strip()
            if line.startswith('# '):
                return line[2:].strip()
        return None

    def extract_title_from_filename(self, filepath: str) -> str:
        """从文件名提取标题

        Args:
            filepath: 文件路径

        Returns:
            文件名(不含扩展名)作为标题
        """
        return Path(filepath).stem