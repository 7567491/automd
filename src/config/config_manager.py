import os
from typing import Dict, Optional
from dotenv import load_dotenv

class ConfigManager:
    """配置管理器，负责加载和管理系统配置"""

    def __init__(self):
        """初始化配置管理器"""
        # 加载.env文件（如果存在）
        load_dotenv()

        # 加载环境变量
        self._load_env_vars()

        # 验证配置
        if not self.validate_config():
            raise ValueError("配置验证失败")

    def _load_env_vars(self):
        """加载环境变量"""
        # 必需的微信公众号配置
        self.wechat_appid = os.getenv('WECHAT_APPID')
        self.wechat_app_secret = os.getenv('WECHAT_APP_SECRET')
        self.wechat_gh_id = os.getenv('WECHAT_GH_ID')

        # 可选配置
        self.default_cover_image = os.getenv('DEFAULT_COVER_IMAGE', '/mnt/www/blog/cc.jpg')

        # 验证必需变量
        required_vars = ['WECHAT_APPID', 'WECHAT_APP_SECRET', 'WECHAT_GH_ID']
        missing_vars = []

        for var in required_vars:
            if not os.getenv(var):
                missing_vars.append(var)

        if missing_vars:
            raise ValueError(f"缺少必需的环境变量: {', '.join(missing_vars)}")

    def validate_config(self) -> bool:
        """验证配置完整性

        Returns:
            bool: 配置是否有效
        """
        try:
            # 检查微信配置
            if not self.wechat_appid:
                return False
            if not self.wechat_app_secret or len(self.wechat_app_secret) < 5:
                return False
            if not self.wechat_gh_id:
                return False

            return True
        except AttributeError:
            return False

    def get_wechat_credentials(self) -> Dict[str, str]:
        """获取微信公众号认证信息

        Returns:
            Dict[str, str]: 包含appid、secret和gh_id的字典
        """
        return {
            'appid': self.wechat_appid,
            'secret': self.wechat_app_secret,
            'gh_id': self.wechat_gh_id
        }