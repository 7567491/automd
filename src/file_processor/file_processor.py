import os
import re
import requests
from pathlib import Path
from typing import Optional
from bs4 import BeautifulSoup

class FileProcessor:
    """文件处理器，负责读取和解析输入文件"""

    SUPPORTED_EXTENSIONS = {
        'markdown': ['.md', '.markdown'],
        'html': ['.html', '.htm']
    }

    def detect_file_type(self, filepath: str) -> str:
        """自动检测文件类型

        Args:
            filepath: 文件路径或URL

        Returns:
            文件类型: 'markdown', 'html', 'unknown'
        """
        # 如果是URL，根据URL判断类型
        if self._is_url(filepath):
            if filepath.endswith('.html') or filepath.endswith('.htm'):
                return 'html'
            elif filepath.endswith('.md') or filepath.endswith('.markdown'):
                return 'markdown'
            else:
                # 默认假设是HTML
                return 'html'

        # 本地文件路径
        file_ext = Path(filepath).suffix.lower()
        for file_type, extensions in self.SUPPORTED_EXTENSIONS.items():
            if file_ext in extensions:
                return file_type

        return "unknown"

    def read_file(self, filepath: str) -> str:
        """读取文件内容

        Args:
            filepath: 文件路径或URL

        Returns:
            文件内容

        Raises:
            FileNotFoundError: 文件不存在
            ValueError: 不支持的文件类型
        """
        # 检查是否为URL
        if self._is_url(filepath):
            return self._read_from_url(filepath)

        # 本地文件处理
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"文件不存在: {filepath}")

        file_type = self.detect_file_type(filepath)
        if file_type == "unknown":
            raise ValueError(f"不支持的文件类型: {filepath}")

        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            return content
        except UnicodeDecodeError:
            # 尝试其他编码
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
        elif file_type == "html":
            return self._validate_html(content)

        return False

    def _validate_markdown(self, content: str) -> bool:
        """验证Markdown内容"""
        # 基本验证：有内容即可
        return len(content.strip()) > 0

    def _validate_html(self, content: str) -> bool:
        """验证HTML内容"""
        try:
            soup = BeautifulSoup(content, 'html.parser')
            # 检查是否有有效的HTML结构
            return len(soup.get_text().strip()) > 0
        except Exception:
            return False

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
        elif file_type == "html":
            title = self._extract_title_from_html(content)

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

    def _extract_title_from_html(self, content: str) -> Optional[str]:
        """从HTML内容提取标题"""
        try:
            soup = BeautifulSoup(content, 'html.parser')

            # 优先从<title>标签提取
            title_tag = soup.find('title')
            if title_tag and title_tag.string:
                return title_tag.string.strip()

            # 其次从<h1>标签提取
            h1_tag = soup.find('h1')
            if h1_tag:
                return h1_tag.get_text().strip()

        except Exception:
            pass

        return None

    def extract_title_from_filename(self, filepath: str) -> str:
        """从文件名提取标题

        Args:
            filepath: 文件路径或URL

        Returns:
            文件名(不含扩展名)作为标题
        """
        if self._is_url(filepath):
            # 从URL中提取文件名
            url_path = filepath.split('/')[-1]
            if '?' in url_path:
                url_path = url_path.split('?')[0]
            return url_path.rsplit('.', 1)[0] if '.' in url_path else url_path
        return Path(filepath).stem

    def _is_url(self, path: str) -> bool:
        """检查是否为URL"""
        return path.startswith(('http://', 'https://'))

    def _read_from_url(self, url: str) -> str:
        """从URL读取内容"""
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()

            # 检查Content-Type中的charset，优先使用UTF-8
            content_type = response.headers.get('content-type', '')
            if 'charset=' in content_type.lower():
                # 从Content-Type头中提取编码
                import re
                charset_match = re.search(r'charset=([^;\s]+)', content_type, re.IGNORECASE)
                if charset_match:
                    response.encoding = charset_match.group(1)

            # 如果还是没有正确的编码，强制使用UTF-8
            if response.encoding is None or response.encoding.lower() in ['iso-8859-1', 'ascii']:
                # 直接尝试UTF-8解码
                try:
                    response.content.decode('utf-8')
                    response.encoding = 'utf-8'
                except UnicodeDecodeError:
                    # 如果UTF-8失败，尝试GBK
                    try:
                        response.content.decode('gbk')
                        response.encoding = 'gbk'
                    except UnicodeDecodeError:
                        response.encoding = 'utf-8'  # 最后兜底使用UTF-8

            return response.text
        except Exception as e:
            raise ValueError(f"无法从URL读取内容: {url}, 错误: {str(e)}")