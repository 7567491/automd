import pytest
import os
from unittest.mock import patch, MagicMock
from src.config.config_manager import ConfigManager

class TestConfigManager:
    """ConfigManager测试用例"""

    def test_init_loads_env_vars(self):
        """测试初始化时加载环境变量"""
        with patch.dict(os.environ, {
            'WECHAT_APPID': 'test_appid',
            'WECHAT_APP_SECRET': 'test_secret',
            'WECHAT_GH_ID': 'test_gh_id'
        }):
            config = ConfigManager()
            assert config.wechat_appid == 'test_appid'
            assert config.wechat_app_secret == 'test_secret'
            assert config.wechat_gh_id == 'test_gh_id'

    def test_missing_required_env_vars_raises_exception(self):
        """测试缺少必需环境变量时抛出异常"""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ValueError, match="缺少必需的环境变量"):
                ConfigManager()

    def test_validate_config_success(self):
        """测试配置验证成功"""
        with patch.dict(os.environ, {
            'WECHAT_APPID': 'wx123',
            'WECHAT_APP_SECRET': 'secret123',
            'WECHAT_GH_ID': 'gh_123'
        }):
            config = ConfigManager()
            assert config.validate_config() is True

    def test_validate_config_failure(self):
        """测试配置验证失败"""
        config = ConfigManager.__new__(ConfigManager)  # 创建实例但不调用__init__
        config.wechat_appid = ''
        config.wechat_app_secret = 'secret'
        config.wechat_gh_id = 'gh_id'
        assert config.validate_config() is False

    def test_get_wechat_credentials(self):
        """测试获取微信认证信息"""
        with patch.dict(os.environ, {
            'WECHAT_APPID': 'wx123',
            'WECHAT_APP_SECRET': 'secret123',
            'WECHAT_GH_ID': 'gh_123'
        }):
            config = ConfigManager()
            credentials = config.get_wechat_credentials()

            expected = {
                'appid': 'wx123',
                'secret': 'secret123',
                'gh_id': 'gh_123'
            }
            assert credentials == expected

    def test_default_cover_image_path(self):
        """测试默认封面图片路径"""
        with patch.dict(os.environ, {
            'WECHAT_APPID': 'wx123',
            'WECHAT_APP_SECRET': 'secret123',
            'WECHAT_GH_ID': 'gh_123'
        }):
            config = ConfigManager()
            assert config.default_cover_image == '/mnt/www/blog/cc.jpg'

    def test_custom_cover_image_path(self):
        """测试自定义封面图片路径"""
        with patch.dict(os.environ, {
            'WECHAT_APPID': 'wx123',
            'WECHAT_APP_SECRET': 'secret123',
            'WECHAT_GH_ID': 'gh_123',
            'DEFAULT_COVER_IMAGE': '/custom/path/cover.jpg'
        }):
            config = ConfigManager()
            assert config.default_cover_image == '/custom/path/cover.jpg'