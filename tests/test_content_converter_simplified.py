import pytest
from unittest.mock import patch, MagicMock
from src.content_converter.content_converter import ContentConverter

class TestContentConverterSimplified:
    """ContentConverter简化版测试用例 - 仅支持Markdown到HTML转换"""

    @pytest.fixture
    def converter(self):
        """创建ContentConverter实例"""
        return ContentConverter()

    def test_convert_to_wechat_markdown_only(self, converter):
        """测试仅支持Markdown文件转换"""
        content = "# 标题\n\n这是**粗体**文本。"
        result = converter.convert_to_wechat(content, "test.md")

        # 验证结果是HTML格式
        assert "<h1" in result
        assert "<strong" in result or "<b" in result

    def test_convert_to_wechat_html_unsupported(self, converter):
        """测试HTML文件不再支持"""
        content = "<h1>标题</h1><p>这是<strong>粗体</strong>文本。</p>"

        # HTML文件应该抛出异常
        with pytest.raises(ValueError, match="不支持的文件类型"):
            converter.convert_to_wechat(content, "test.html")

    def test_convert_to_wechat_url_unsupported(self, converter):
        """测试URL不再支持"""
        content = "# 标题\n\n内容"

        # URL应该抛出异常
        with pytest.raises(ValueError, match="不支持的文件类型"):
            converter.convert_to_wechat(content, "https://example.com/test.md")

    def test_markdown_to_wechat_basic_syntax(self, converter):
        """测试基础Markdown语法转换"""
        markdown_content = """# 一级标题
## 二级标题
### 三级标题

这是一个段落。

**粗体文本**和*斜体文本*。

- 无序列表项1
- 无序列表项2

1. 有序列表项1
2. 有序列表项2

`内联代码`

```python
print('代码块')
```

[链接](https://example.com)
"""
        result = converter.markdown_to_wechat(markdown_content)

        # 验证基础语法转换
        assert "<h1" in result
        assert "<h2" in result
        assert "<h3" in result
        assert "<p" in result
        assert "<strong" in result or "<b" in result
        assert "<em" in result or "<i" in result
        assert "<ul" in result  # 无序列表
        assert "<li" in result  # 列表项
        assert "<code" in result  # 代码
        assert "<pre" in result or "代码块" in result  # 代码块
        assert "<a" in result  # 链接

    def test_markdown_to_wechat_tables(self, converter):
        """测试Markdown表格转换"""
        markdown_content = """
| 列1 | 列2 | 列3 |
|-----|-----|-----|
| 数据1 | 数据2 | 数据3 |
| 数据4 | 数据5 | 数据6 |
"""
        result = converter.markdown_to_wechat(markdown_content)

        # 验证表格转换
        assert "<table" in result
        assert "<thead" in result or "<th" in result
        assert "<tbody" in result or "<tr" in result
        assert "<td" in result

    def test_markdown_to_wechat_empty_content(self, converter):
        """测试空内容处理"""
        result = converter.markdown_to_wechat("")
        assert result == ""

        result = converter.markdown_to_wechat("   ")
        assert result.strip() == ""

    def test_markdown_to_wechat_no_wechat_client(self, converter):
        """测试不提供微信客户端时的处理"""
        content = "# 标题\n\n段落内容"
        result = converter.markdown_to_wechat(content)

        # 应该能正常转换，但没有特殊处理
        assert "<h1" in result
        assert "<p" in result or content.replace('\n\n', '') in result

    def test_convert_unsupported_file_type(self, converter):
        """测试转换不支持的文件类型"""
        with pytest.raises(ValueError, match="不支持的文件类型"):
            converter.convert_to_wechat("content", "test.txt")

        with pytest.raises(ValueError, match="不支持的文件类型"):
            converter.convert_to_wechat("content", "document.pdf")

    def test_empty_content_conversion(self, converter):
        """测试空内容转换"""
        result = converter.convert_to_wechat("", "test.md")
        assert result == ""

        result = converter.convert_to_wechat("   ", "test.md")
        assert result == ""

    def test_detect_file_type_markdown(self, converter):
        """测试文件类型检测 - 仅支持Markdown"""
        # Markdown文件应该被识别
        assert converter._detect_file_type("test.md") == "markdown"
        assert converter._detect_file_type("README.markdown") == "markdown"

    def test_detect_file_type_unsupported(self, converter):
        """测试文件类型检测 - 不支持的类型"""
        # HTML和其他文件应该不被支持
        assert converter._detect_file_type("test.html") == "unknown"
        assert converter._detect_file_type("test.txt") == "unknown"
        assert converter._detect_file_type("document.pdf") == "unknown"

    def test_markdown_with_special_characters(self, converter):
        """测试包含特殊字符的Markdown"""
        content = "# 中文标题\n\n包含中文的段落，以及特殊字符：&、<、>、\"、'"
        result = converter.markdown_to_wechat(content)

        # 应该正确处理中文和特殊字符
        assert "<h1" in result
        assert "中文标题" in result
        assert "中文的段落" in result