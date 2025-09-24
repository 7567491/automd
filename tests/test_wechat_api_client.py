import pytest
import json
from unittest.mock import patch, MagicMock, mock_open
from src.wechat_api.wechat_client import WeChatAPIClient
from src.config.config_manager import ConfigManager

class TestWeChatAPIClient:
    """WeChatAPIClient测试用例"""

    @pytest.fixture
    def mock_config(self):
        """模拟配置管理器"""
        config = MagicMock(spec=ConfigManager)
        config.get_wechat_credentials.return_value = {
            'appid': 'wx123456789',
            'secret': 'test_secret_key',
            'gh_id': 'gh_test123'
        }
        return config

    @pytest.fixture
    def client(self, mock_config):
        """创建WeChatAPIClient实例"""
        return WeChatAPIClient(mock_config)

    @patch('requests.get')
    def test_get_access_token_success(self, mock_get, client):
        """测试成功获取access_token"""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'access_token': 'test_access_token_123',
            'expires_in': 7200
        }
        mock_response.status_code = 200
        mock_get.return_value = mock_response

        token = client.get_access_token()

        assert token == 'test_access_token_123'
        assert client.access_token == 'test_access_token_123'
        mock_get.assert_called_once()

    @patch('requests.get')
    def test_get_access_token_error(self, mock_get, client):
        """测试获取access_token失败"""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'errcode': 40001,
            'errmsg': 'invalid credential'
        }
        mock_response.status_code = 200
        mock_get.return_value = mock_response

        with pytest.raises(Exception, match="获取access_token失败"):
            client.get_access_token()

    @patch('requests.post')
    @patch('builtins.open', new_callable=mock_open, read_data=b'fake_image_data')
    @patch('os.path.exists', return_value=True)
    def test_upload_media_success(self, mock_exists, mock_file, mock_post, client):
        """测试成功上传媒体文件"""
        client.access_token = 'test_token'

        mock_response = MagicMock()
        mock_response.json.return_value = {
            'type': 'thumb',
            'media_id': 'test_media_id_123',
            'created_at': 1234567890
        }
        mock_response.status_code = 200
        mock_post.return_value = mock_response

        media_id = client.upload_media('/test/path/cover.jpg')

        assert media_id == 'test_media_id_123'
        mock_post.assert_called_once()

    @patch('builtins.open', new_callable=mock_open, read_data=b'fake_image_data')
    @patch('os.path.exists', return_value=False)
    def test_upload_media_file_not_exists(self, mock_exists, mock_file, client):
        """测试上传不存在的文件"""
        with pytest.raises(FileNotFoundError, match="封面图片文件不存在"):
            client.upload_media('/nonexistent/path.jpg')

    @patch('requests.post')
    def test_create_draft_success(self, mock_post, client):
        """测试成功创建草稿"""
        client.access_token = 'test_token'

        # 模拟上传封面图片
        with patch.object(client, 'upload_media', return_value='media_123'):
            mock_response = MagicMock()
            mock_response.json.return_value = {
                'media_id': 'draft_media_id_456'
            }
            mock_response.status_code = 200
            mock_post.return_value = mock_response

            result = client.create_draft('测试标题', '<h1>测试内容</h1>', '/test/cover.jpg')

            assert result['success'] is True
            assert result['draft_id'] == 'draft_media_id_456'
            mock_post.assert_called_once()

    @patch('requests.post')
    def test_create_draft_error(self, mock_post, client):
        """测试创建草稿失败"""
        client.access_token = 'test_token'

        with patch.object(client, 'upload_media', return_value='media_123'):
            mock_response = MagicMock()
            mock_response.json.return_value = {
                'errcode': 40001,
                'errmsg': 'invalid credential'
            }
            mock_response.status_code = 200
            mock_post.return_value = mock_response

            result = client.create_draft('测试标题', '<h1>测试内容</h1>', '/test/cover.jpg')

            assert result['success'] is False
            assert 'invalid credential' in result['message']

    def test_handle_api_error(self, client):
        """测试API错误处理"""
        # 测试带有errcode的错误响应
        error_response = {
            'errcode': 40001,
            'errmsg': 'invalid credential'
        }

        with pytest.raises(Exception, match="API调用失败"):
            client.handle_api_error(error_response)

        # 测试正常响应
        success_response = {
            'access_token': 'test_token',
            'expires_in': 7200
        }

        # 不应该抛出异常
        client.handle_api_error(success_response)

    @patch('requests.get')
    def test_token_cache_mechanism(self, mock_get, client):
        """测试token缓存机制"""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'access_token': 'cached_token_123',
            'expires_in': 7200
        }
        mock_response.status_code = 200
        mock_get.return_value = mock_response

        # 第一次调用
        token1 = client.get_access_token()
        # 第二次调用应该使用缓存
        token2 = client.get_access_token()

        assert token1 == token2 == 'cached_token_123'
        # 只应该调用一次API
        mock_get.assert_called_once()

    def test_retry_mechanism(self, client):
        """测试重试机制"""
        with patch('requests.get') as mock_get:
            # 前两次调用失败，第三次成功
            mock_get.side_effect = [
                Exception("Network error"),
                Exception("Network error"),
                MagicMock(
                    status_code=200,
                    json=lambda: {'access_token': 'retry_token', 'expires_in': 7200}
                )
            ]

            token = client.get_access_token()
            assert token == 'retry_token'
            assert mock_get.call_count == 3