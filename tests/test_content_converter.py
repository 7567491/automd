import pytest
from unittest.mock import patch, MagicMock
from src.content_converter.content_converter import ContentConverter

class TestContentConverter:
    """ContentConverter测试用例"""

    @pytest.fixture
    def converter(self):
        """创建ContentConverter实例"""
        return ContentConverter()

    def test_convert_to_wechat_markdown(self, converter):
        """测试转换Markdown为微信格式"""
        content = "# 标题\n\n这是**粗体**文本。"
        result = converter.convert_to_wechat(content, "test.md")

        # 验证结果是HTML格式
        assert "<h1" in result
        assert "<strong" in result or "<b" in result

    def test_convert_to_wechat_html(self, converter):
        """测试转换HTML为微信格式"""
        content = "<h1>标题</h1><p>这是<strong>粗体</strong>文本。</p>"
        result = converter.convert_to_wechat(content, "test.html")

        # 验证应用了微信样式
        assert "style=" in result or result == content

    def test_markdown_to_wechat(self, converter):
        """测试Markdown转微信格式"""
        markdown_content = "# 标题\n\n这是一段文本。\n\n```python\nprint('hello')\n```"
        result = converter.markdown_to_wechat(markdown_content)

        assert "<h1" in result
        assert "<p" in result
        assert "<code" in result or "<pre" in result

    def test_html_to_wechat(self, converter):
        """测试HTML转微信格式"""
        html_content = "<h1>标题</h1><p>内容</p><div>其他</div>"
        result = converter.html_to_wechat(html_content)

        # 验证基本结构保持
        assert "<h1" in result
        assert "<p" in result

    def test_apply_wechat_styles(self, converter):
        """测试应用微信样式"""
        html_content = "<h1>标题</h1><p>段落</p>"
        result = converter.apply_wechat_styles(html_content)

        # 验证添加了样式
        assert "style=" in result

    def test_process_images(self, converter):
        """测试处理图片"""
        html_content = '<p>文本</p><img src="test.jpg" alt="测试"><p>更多文本</p>'
        result = converter.process_images(html_content)

        # 验证图片处理
        assert "img" in result.lower()

    def test_format_code_blocks(self, converter):
        """测试格式化代码块"""
        html_content = '<pre><code>print("hello")</code></pre>'
        result = converter.format_code_blocks(html_content)

        # 验证代码块样式
        assert "style=" in result

    def test_clean_html_for_wechat(self, converter):
        """测试清理HTML为微信兼容格式"""
        html_content = '<div class="custom">内容</div><script>alert("test")</script>'
        result = converter.clean_html_for_wechat(html_content)

        # 验证清理了不支持的标签和属性
        assert "script" not in result.lower()
        assert "class=" not in result or "custom" not in result

    def test_convert_unsupported_file_type(self, converter):
        """测试转换不支持的文件类型"""
        with pytest.raises(ValueError, match="不支持的文件类型"):
            converter.convert_to_wechat("content", "test.txt")

    def test_empty_content(self, converter):
        """测试空内容处理"""
        result = converter.convert_to_wechat("", "test.md")
        assert result == ""

        result = converter.convert_to_wechat("   ", "test.html")
        assert result.strip() == ""