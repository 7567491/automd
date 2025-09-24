import pytest
import tempfile
import os
from pathlib import Path
from unittest.mock import patch, mock_open
from src.file_processor.file_processor import FileProcessor

class TestFileProcessor:
    """FileProcessor测试用例"""

    @pytest.fixture
    def processor(self):
        """创建FileProcessor实例"""
        return FileProcessor()

    def test_detect_file_type_markdown(self, processor):
        """测试检测Markdown文件类型"""
        assert processor.detect_file_type("test.md") == "markdown"
        assert processor.detect_file_type("TEST.MD") == "markdown"
        assert processor.detect_file_type("readme.markdown") == "markdown"

    def test_detect_file_type_html(self, processor):
        """测试检测HTML文件类型"""
        assert processor.detect_file_type("test.html") == "html"
        assert processor.detect_file_type("TEST.HTML") == "html"
        assert processor.detect_file_type("index.htm") == "html"

    def test_detect_file_type_unsupported(self, processor):
        """测试检测不支持的文件类型"""
        assert processor.detect_file_type("test.txt") == "unknown"
        assert processor.detect_file_type("test.pdf") == "unknown"
        assert processor.detect_file_type("test") == "unknown"

    def test_read_file_markdown(self, processor):
        """测试读取Markdown文件"""
        content = "# 测试标题\n\n这是测试内容。"

        with patch("builtins.open", mock_open(read_data=content)):
            with patch("os.path.exists", return_value=True):
                result = processor.read_file("test.md")
                assert result == content

    def test_read_file_html(self, processor):
        """测试读取HTML文件"""
        content = "<h1>测试标题</h1><p>这是测试内容。</p>"

        with patch("builtins.open", mock_open(read_data=content)):
            with patch("os.path.exists", return_value=True):
                result = processor.read_file("test.html")
                assert result == content

    def test_read_file_not_exists(self, processor):
        """测试读取不存在的文件"""
        with pytest.raises(FileNotFoundError, match="文件不存在"):
            processor.read_file("nonexistent.md")

    def test_read_file_unsupported_type(self, processor):
        """测试读取不支持的文件类型"""
        with patch("os.path.exists", return_value=True):
            with pytest.raises(ValueError, match="不支持的文件类型"):
                processor.read_file("test.txt")

    def test_validate_file_valid_markdown(self, processor):
        """测试验证有效的Markdown文件"""
        content = "# 标题\n\n正文内容"
        assert processor.validate_file(content, "markdown") is True

    def test_validate_file_valid_html(self, processor):
        """测试验证有效的HTML文件"""
        content = "<html><body><h1>标题</h1><p>内容</p></body></html>"
        assert processor.validate_file(content, "html") is True

    def test_validate_file_empty_content(self, processor):
        """测试验证空内容"""
        assert processor.validate_file("", "markdown") is False
        assert processor.validate_file("   ", "html") is False

    def test_extract_title_from_markdown(self, processor):
        """测试从Markdown提取标题"""
        content = "# 这是标题\n\n正文内容"
        title = processor.extract_title(content, "test.md")
        assert title == "这是标题"

    def test_extract_title_from_html(self, processor):
        """测试从HTML提取标题"""
        content = "<html><head><title>HTML标题</title></head><body><h1>内容标题</h1></body></html>"
        title = processor.extract_title(content, "test.html")
        assert title == "HTML标题"

    def test_extract_title_no_title(self, processor):
        """测试提取不到标题时使用文件名"""
        content = "没有标题的内容"
        title = processor.extract_title(content, "/path/to/test.md")
        assert title == "test"

    def test_extract_title_from_filename(self, processor):
        """测试从文件名提取标题"""
        title = processor.extract_title_from_filename("/path/to/我的文章.md")
        assert title == "我的文章"

        title = processor.extract_title_from_filename("simple_file.html")
        assert title == "simple_file"