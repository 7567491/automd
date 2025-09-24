import pytest
import tempfile
import os
from unittest.mock import patch, MagicMock
from src.config.config_manager import ConfigManager
from src.file_processor.file_processor import FileProcessor
from src.content_converter.content_converter import ContentConverter
from src.wechat_api.wechat_client import WeChatAPIClient

class TestIntegration:
    """集成测试"""

    @pytest.fixture
    def temp_markdown_file(self):
        """创建临时Markdown文件"""
        content = """# 测试文章

这是一篇测试文章的**粗体**内容。

## 二级标题

- 列表项1
- 列表项2

```python
print("Hello, WeChat!")
```

> 这是一段引用内容。
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False, encoding='utf-8') as f:
            f.write(content)
            f.flush()
            yield f.name
        os.unlink(f.name)

    @pytest.fixture
    def temp_html_file(self):
        """创建临时HTML文件"""
        content = """<!DOCTYPE html>
<html>
<head>
    <title>HTML测试文章</title>
</head>
<body>
    <h1>HTML测试标题</h1>
    <p>这是HTML文章的<strong>粗体</strong>内容。</p>
    <img src="test.jpg" alt="测试图片">
</body>
</html>"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False, encoding='utf-8') as f:
            f.write(content)
            f.flush()
            yield f.name
        os.unlink(f.name)

    @patch.dict(os.environ, {
        'WECHAT_APPID': 'wx_test_123',
        'WECHAT_APP_SECRET': 'test_secret_456',
        'WECHAT_GH_ID': 'gh_test_789'
    })
    def test_complete_workflow_markdown(self, temp_markdown_file):
        """测试完整的Markdown处理工作流"""
        # 1. 初始化各个组件
        config_manager = ConfigManager()
        file_processor = FileProcessor()
        content_converter = ContentConverter()

        # 2. 读取文件
        content = file_processor.read_file(temp_markdown_file)
        assert content is not None
        assert "# 测试文章" in content

        # 3. 提取标题
        title = file_processor.extract_title(content, temp_markdown_file)
        assert title == "测试文章"

        # 4. 转换内容格式
        wechat_content = content_converter.convert_to_wechat(content, temp_markdown_file)
        assert "<h1" in wechat_content
        assert "style=" in wechat_content
        assert "<strong" in wechat_content
        assert "<code" in wechat_content or "<pre" in wechat_content

    @patch.dict(os.environ, {
        'WECHAT_APPID': 'wx_test_123',
        'WECHAT_APP_SECRET': 'test_secret_456',
        'WECHAT_GH_ID': 'gh_test_789'
    })
    def test_complete_workflow_html(self, temp_html_file):
        """测试完整的HTML处理工作流"""
        # 1. 初始化各个组件
        config_manager = ConfigManager()
        file_processor = FileProcessor()
        content_converter = ContentConverter()

        # 2. 读取文件
        content = file_processor.read_file(temp_html_file)
        assert content is not None

        # 3. 提取标题
        title = file_processor.extract_title(content, temp_html_file)
        assert title == "HTML测试文章"

        # 4. 转换内容格式
        wechat_content = content_converter.convert_to_wechat(content, temp_html_file)
        assert "<h1" in wechat_content
        assert "style=" in wechat_content
        assert "img" in wechat_content.lower()

    @patch.dict(os.environ, {
        'WECHAT_APPID': 'wx_test_123',
        'WECHAT_APP_SECRET': 'test_secret_456',
        'WECHAT_GH_ID': 'gh_test_789'
    })
    @patch('src.wechat_api.wechat_client.requests')
    @patch('os.path.exists')
    def test_complete_workflow_with_wechat_api(self, mock_exists, mock_requests, temp_markdown_file):
        """测试包含微信API调用的完整工作流"""
        # 模拟封面图片文件存在
        mock_exists.return_value = True

        # 模拟微信API响应
        # 获取access_token的响应
        mock_token_response = MagicMock()
        mock_token_response.json.return_value = {
            'access_token': 'test_token_123',
            'expires_in': 7200
        }
        mock_token_response.status_code = 200

        # 上传媒体文件的响应
        mock_media_response = MagicMock()
        mock_media_response.json.return_value = {
            'type': 'thumb',
            'media_id': 'test_media_456',
            'created_at': 1234567890
        }
        mock_media_response.status_code = 200

        # 创建草稿的响应
        mock_draft_response = MagicMock()
        mock_draft_response.json.return_value = {
            'media_id': 'draft_789'
        }
        mock_draft_response.status_code = 200

        # 配置mock请求
        mock_requests.get.return_value = mock_token_response
        mock_requests.post.side_effect = [mock_media_response, mock_draft_response]

        # 1. 初始化所有组件
        config_manager = ConfigManager()
        file_processor = FileProcessor()
        content_converter = ContentConverter()
        wechat_client = WeChatAPIClient(config_manager)

        # 2. 处理文件
        content = file_processor.read_file(temp_markdown_file)
        title = file_processor.extract_title(content, temp_markdown_file)
        wechat_content = content_converter.convert_to_wechat(content, temp_markdown_file)

        # 3. 模拟读取封面图片文件
        with patch("builtins.open", create=True) as mock_open:
            mock_open.return_value.__enter__.return_value.read.return_value = b"fake_image_data"

            # 4. 上传到微信公众号
            result = wechat_client.create_draft(
                title,
                wechat_content,
                '/mnt/www/blog/cc.jpg'
            )

            # 5. 验证结果
            assert result['success'] is True
            assert result['draft_id'] == 'draft_789'

            # 验证API调用
            assert mock_requests.get.called  # 获取token
            assert mock_requests.post.call_count == 2  # 上传媒体 + 创建草稿

    def test_error_handling_unsupported_file(self):
        """测试不支持文件类型的错误处理"""
        config_manager = ConfigManager.__new__(ConfigManager)  # 避免环境变量检查
        file_processor = FileProcessor()

        # 创建不支持的文件
        with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as f:
            f.write(b"test content")
            temp_file = f.name

        try:
            with pytest.raises(ValueError, match="不支持的文件类型"):
                file_processor.read_file(temp_file)
        finally:
            os.unlink(temp_file)

    def test_error_handling_missing_env_vars(self):
        """测试缺少环境变量的错误处理"""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ValueError, match="缺少必需的环境变量"):
                ConfigManager()

    def test_component_integration(self):
        """测试组件间集成"""
        # 测试各组件能正确协作
        markdown_content = "# 标题\n\n内容"

        with patch.dict(os.environ, {
            'WECHAT_APPID': 'wx123',
            'WECHAT_APP_SECRET': 'secret123',
            'WECHAT_GH_ID': 'gh_123'
        }):
            config = ConfigManager()
            converter = ContentConverter()

            # 验证配置正确传递
            credentials = config.get_wechat_credentials()
            assert credentials['appid'] == 'wx123'

            # 验证转换器工作正常
            result = converter.markdown_to_wechat(markdown_content)
            assert "<h1" in result
            assert "style=" in result