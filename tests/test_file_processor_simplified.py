import pytest
import tempfile
import os
from pathlib import Path
from unittest.mock import patch, mock_open
from src.file_processor.file_processor import FileProcessor

class TestFileProcessorSimplified:
    """FileProcessor简化版测试用例 - 仅支持Markdown文件"""

    @pytest.fixture
    def processor(self):
        """创建FileProcessor实例"""
        return FileProcessor()

    def test_detect_file_type_markdown(self, processor):
        """测试检测Markdown文件类型"""
        assert processor.detect_file_type("test.md") == "markdown"
        assert processor.detect_file_type("TEST.MD") == "markdown"
        assert processor.detect_file_type("readme.markdown") == "markdown"

    def test_detect_file_type_unsupported(self, processor):
        """测试检测不支持的文件类型（HTML和其他）"""
        # HTML文件现在应该返回unsupported
        assert processor.detect_file_type("test.html") == "unsupported"
        assert processor.detect_file_type("TEST.HTML") == "unsupported"
        assert processor.detect_file_type("index.htm") == "unsupported"

        # 其他不支持的文件类型
        assert processor.detect_file_type("test.txt") == "unsupported"
        assert processor.detect_file_type("test.pdf") == "unsupported"
        assert processor.detect_file_type("test") == "unsupported"

    def test_read_file_markdown(self, processor):
        """测试读取Markdown文件"""
        content = "# 测试标题\n\n这是测试内容。"

        with patch("builtins.open", mock_open(read_data=content)):
            with patch("os.path.exists", return_value=True):
                result = processor.read_file("test.md")
                assert result == content

    def test_read_file_not_exists(self, processor):
        """测试读取不存在的文件"""
        with pytest.raises(FileNotFoundError, match="文件不存在"):
            processor.read_file("nonexistent.md")

    def test_read_file_unsupported_type(self, processor):
        """测试读取不支持的文件类型（包括HTML）"""
        with patch("os.path.exists", return_value=True):
            # HTML文件现在不支持
            with pytest.raises(ValueError, match="不支持的文件类型"):
                processor.read_file("test.html")

            # 其他不支持的文件类型
            with pytest.raises(ValueError, match="不支持的文件类型"):
                processor.read_file("test.txt")

    def test_read_file_encoding_utf8(self, processor):
        """测试读取UTF-8编码的Markdown文件"""
        content = "# 中文标题\n\n这是中文内容。"

        with patch("builtins.open", mock_open(read_data=content)):
            with patch("os.path.exists", return_value=True):
                result = processor.read_file("test.md")
                assert result == content

    def test_read_file_encoding_gbk_fallback(self, processor):
        """测试当UTF-8失败时回退到GBK编码"""
        content = "# 中文标题\n\n这是中文内容。"

        # 模拟UTF-8解码失败，GBK成功
        with patch("builtins.open") as mock_file:
            mock_file.side_effect = [
                UnicodeDecodeError('utf-8', b'', 0, 1, 'invalid utf-8'),
                mock_open(read_data=content).return_value
            ]
            with patch("os.path.exists", return_value=True):
                result = processor.read_file("test.md")
                assert result == content

    def test_validate_file_valid_markdown(self, processor):
        """测试验证有效的Markdown文件"""
        content = "# 标题\n\n正文内容"
        assert processor.validate_file(content, "markdown") is True

    def test_validate_file_empty_content(self, processor):
        """测试验证空内容"""
        assert processor.validate_file("", "markdown") is False
        assert processor.validate_file("   ", "markdown") is False

    def test_validate_file_unsupported_type(self, processor):
        """测试验证不支持的文件类型返回False"""
        content = "<html><body><h1>标题</h1></body></html>"
        assert processor.validate_file(content, "html") is False
        assert processor.validate_file(content, "unknown") is False

    def test_extract_title_from_markdown(self, processor):
        """测试从Markdown提取标题"""
        content = "# 这是标题\n\n正文内容"
        title = processor.extract_title(content, "test.md")
        assert title == "这是标题"

    def test_extract_title_no_title_use_filename(self, processor):
        """测试提取不到标题时使用文件名"""
        content = "没有标题的内容"
        title = processor.extract_title(content, "/path/to/test.md")
        assert title == "test"

    def test_extract_title_from_filename(self, processor):
        """测试从文件名提取标题"""
        title = processor.extract_title_from_filename("/path/to/我的文章.md")
        assert title == "我的文章"

        title = processor.extract_title_from_filename("simple_file.md")
        assert title == "simple_file"

    def test_extract_title_h1_with_spaces(self, processor):
        """测试提取带有空格的H1标题"""
        content = "#   带空格的标题   \n\n正文内容"
        title = processor.extract_title(content, "test.md")
        assert title == "带空格的标题"

    def test_extract_title_multiple_h1(self, processor):
        """测试提取多个H1标题时取第一个"""
        content = "# 第一个标题\n\n内容\n\n# 第二个标题\n\n更多内容"
        title = processor.extract_title(content, "test.md")
        assert title == "第一个标题"