import requests
import json
import time
import os
from typing import Dict, Optional
from src.config.config_manager import ConfigManager
from src.utils.logger import setup_logger

class WeChatAPIClient:
    """微信公众号API客户端"""

    def __init__(self, config_manager: ConfigManager):
        """初始化API客户端

        Args:
            config_manager: 配置管理器实例
        """
        self.config_manager = config_manager
        self.logger = setup_logger('wechat_client')

        # 获取微信认证信息
        self.credentials = config_manager.get_wechat_credentials()
        self.appid = self.credentials['appid']
        self.secret = self.credentials['secret']

        # Token相关
        self.access_token = None
        self.token_expires_at = 0

        # API基础URL
        self.base_url = 'https://api.weixin.qq.com'

        # 重试配置
        self.max_retries = 3
        self.retry_delay = 1

    def get_access_token(self) -> str:
        """获取access_token

        Returns:
            access_token字符串

        Raises:
            Exception: 获取失败时抛出异常
        """
        # 检查token是否已缓存且未过期
        current_time = time.time()
        if self.access_token and current_time < self.token_expires_at:
            return self.access_token

        url = f"{self.base_url}/cgi-bin/token"
        params = {
            'grant_type': 'client_credential',
            'appid': self.appid,
            'secret': self.secret
        }

        for attempt in range(self.max_retries):
            try:
                self.logger.info(f"获取access_token，尝试第{attempt + 1}次")
                response = requests.get(url, params=params, timeout=30)
                response.raise_for_status()

                result = response.json()
                self.handle_api_error(result)

                # 成功获取token
                self.access_token = result['access_token']
                expires_in = result.get('expires_in', 7200)
                # 提前5分钟过期，避免边界情况
                self.token_expires_at = current_time + expires_in - 300

                self.logger.info("access_token获取成功")
                return self.access_token

            except Exception as e:
                self.logger.warning(f"获取access_token失败，尝试{attempt + 1}/{self.max_retries}: {str(e)}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                else:
                    raise Exception(f"获取access_token失败: {str(e)}")

    def upload_media(self, filepath: str, media_type: str = 'thumb') -> str:
        """上传媒体文件

        Args:
            filepath: 文件路径
            media_type: 媒体类型，默认为thumb（缩略图）

        Returns:
            media_id

        Raises:
            FileNotFoundError: 文件不存在
            Exception: 上传失败
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"封面图片文件不存在: {filepath}")

        # 确保有access_token
        if not self.access_token:
            self.get_access_token()

        url = f"{self.base_url}/cgi-bin/media/upload"
        params = {
            'access_token': self.access_token,
            'type': media_type
        }

        try:
            with open(filepath, 'rb') as f:
                files = {
                    'media': (os.path.basename(filepath), f, self._get_content_type(filepath))
                }

                self.logger.info(f"上传媒体文件: {filepath}")
                response = requests.post(url, params=params, files=files, timeout=60)
                response.raise_for_status()

                result = response.json()
                self.logger.info(f"上传响应: {result}")
                self.handle_api_error(result)

                # 对于thumb类型，字段名是thumb_media_id
                if media_type == 'thumb':
                    if 'thumb_media_id' not in result:
                        raise Exception(f"API响应中缺少thumb_media_id字段: {result}")
                    media_id = result['thumb_media_id']
                else:
                    if 'media_id' not in result:
                        raise Exception(f"API响应中缺少media_id字段: {result}")
                    media_id = result['media_id']
                self.logger.info(f"媒体文件上传成功，media_id: {media_id}")
                return media_id

        except Exception as e:
            self.logger.error(f"上传媒体文件失败: {str(e)}")
            raise Exception(f"上传媒体文件失败: {str(e)}")

    def get_media_from_library(self, filename: str, media_type: str = 'image') -> Optional[str]:
        """从素材库获取指定文件名的media_id

        Args:
            filename: 要查找的文件名
            media_type: 素材类型，默认为image

        Returns:
            找到的media_id，如果没找到返回None
        """
        try:
            # 确保有access_token
            if not self.access_token:
                self.get_access_token()

            url = f"{self.base_url}/cgi-bin/material/batchget_material"
            params = {
                'access_token': self.access_token
            }

            # 分页搜索，最多搜索100个素材
            for offset in range(0, 100, 20):
                data = {
                    'type': media_type,
                    'offset': offset,
                    'count': 20
                }

                self.logger.info(f"从素材库搜索文件: {filename} (offset: {offset})")
                response = requests.post(
                    url,
                    params=params,
                    data=json.dumps(data),
                    headers={'Content-Type': 'application/json'},
                    timeout=30
                )
                response.raise_for_status()

                result = response.json()
                self.handle_api_error(result)

                items = result.get('item', [])
                if not items:
                    break  # 没有更多素材了

                for item in items:
                    if item.get('name', '') == filename:
                        media_id = item.get('media_id')
                        self.logger.info(f"找到素材库文件 {filename}, media_id: {media_id}")
                        return media_id

            self.logger.warning(f"素材库中未找到文件: {filename}")
            return None

        except Exception as e:
            self.logger.error(f"搜索素材库失败: {str(e)}")
            return None

    def upload_permanent_media(self, filepath: str, media_type: str = 'image') -> Optional[str]:
        """上传永久素材

        Args:
            filepath: 文件路径
            media_type: 素材类型，默认为image

        Returns:
            media_id，上传失败返回None
        """
        if not os.path.exists(filepath):
            self.logger.error(f"文件不存在: {filepath}")
            return None

        # 确保有access_token
        if not self.access_token:
            self.get_access_token()

        url = f"{self.base_url}/cgi-bin/material/add_material"
        params = {
            'access_token': self.access_token,
            'type': media_type
        }

        try:
            filename = os.path.basename(filepath)

            # 检查是否已存在于素材库中
            existing_media_id = self.get_media_from_library(filename, media_type)
            if existing_media_id:
                self.logger.info(f"文件 {filename} 已存在于素材库，media_id: {existing_media_id}")
                return existing_media_id

            # 上传新素材
            with open(filepath, 'rb') as f:
                files = {
                    'media': (filename, f, self._get_content_type(filepath))
                }

                self.logger.info(f"上传永久素材: {filepath}")
                response = requests.post(url, params=params, files=files, timeout=120)
                response.raise_for_status()

                result = response.json()
                self.logger.info(f"上传永久素材响应: {result}")
                self.handle_api_error(result)

                media_id = result.get('media_id')
                if not media_id:
                    raise Exception(f"API响应中缺少media_id字段: {result}")

                self.logger.info(f"永久素材上传成功，media_id: {media_id}")
                return media_id

        except Exception as e:
            self.logger.error(f"上传永久素材失败: {str(e)}")
            return None

    def upload_image_for_article(self, filepath: str) -> Optional[str]:
        """上传图文消息内的图片，获取URL

        Args:
            filepath: 图片文件路径

        Returns:
            图片URL，上传失败返回None
        """
        if not os.path.exists(filepath):
            self.logger.error(f"文件不存在: {filepath}")
            return None

        # 确保有access_token
        if not self.access_token:
            self.get_access_token()

        url = f"{self.base_url}/cgi-bin/media/uploadimg"
        params = {
            'access_token': self.access_token
        }

        try:
            filename = os.path.basename(filepath)

            with open(filepath, 'rb') as f:
                files = {
                    'media': (filename, f, self._get_content_type(filepath))
                }

                self.logger.info(f"上传图文消息图片: {filepath}")
                response = requests.post(url, params=params, files=files, timeout=120)
                response.raise_for_status()

                result = response.json()
                self.logger.info(f"上传图文消息图片响应: {result}")
                self.handle_api_error(result)

                img_url = result.get('url')
                if not img_url:
                    raise Exception(f"API响应中缺少url字段: {result}")

                self.logger.info(f"图文消息图片上传成功，URL: {img_url}")
                return img_url

        except Exception as e:
            self.logger.error(f"上传图文消息图片失败: {str(e)}")
            return None

    def create_draft(self, title: str, content: str, cover_image: str) -> Dict:
        """创建草稿

        Args:
            title: 文章标题
            content: 文章内容（HTML格式）
            cover_image: 封面图片路径

        Returns:
            包含成功状态和草稿ID的字典
        """
        try:
            # 确保有access_token
            if not self.access_token:
                self.get_access_token()

            # 获取封面图片的media_id
            thumb_media_id = None

            # 检查是否只是文件名（没有路径），如果是则从素材库获取
            if '/' not in cover_image and '\\' not in cover_image:
                # 纯文件名，从素材库获取
                self.logger.info(f"从素材库获取封面: {cover_image}")
                thumb_media_id = self.get_media_from_library(cover_image)
            else:
                # 包含路径，检查是否是CC.jpg文件
                cover_filename = os.path.basename(cover_image)
                if cover_filename.lower() == 'cc.jpg':
                    self.logger.info("检测到CC.jpg文件，尝试从素材库获取")
                    thumb_media_id = self.get_media_from_library('CC.jpg')

            # 如果素材库没找到，则尝试上传
            if not thumb_media_id:
                try:
                    self.logger.info("从素材库未找到，尝试上传封面图片")
                    thumb_media_id = self.upload_media(cover_image, 'thumb')
                except Exception as e:
                    self.logger.warning(f"封面图片上传失败，将不使用封面: {str(e)}")
                    # 继续创建草稿，但不使用封面图片

            # 创建草稿
            url = f"{self.base_url}/cgi-bin/draft/add"
            params = {
                'access_token': self.access_token
            }

            # 构造文章数据
            article_data = {
                "title": title,
                "author": "",
                "digest": self._extract_digest(content),
                "content": content,
                "content_source_url": "",
                "need_open_comment": 0,
                "only_fans_can_comment": 0
            }

            # 只有在成功获取到封面图片media_id时才设置相关字段
            if thumb_media_id:
                article_data["thumb_media_id"] = thumb_media_id
                article_data["show_cover_pic"] = 1
                self.logger.info(f"设置封面图片，media_id: {thumb_media_id}")
            else:
                article_data["show_cover_pic"] = 0
                self.logger.info("未设置封面图片")

            articles_data = {
                "articles": [article_data]
            }

            self.logger.info(f"创建草稿: {title}")
            self.logger.info(f"草稿数据: {json.dumps(articles_data, ensure_ascii=False, indent=2)}")
            response = requests.post(
                url,
                params=params,
                data=json.dumps(articles_data, ensure_ascii=False).encode('utf-8'),
                headers={'Content-Type': 'application/json; charset=utf-8'},
                timeout=60
            )
            response.raise_for_status()

            result = response.json()
            self.logger.info(f"草稿创建响应: {result}")
            self.handle_api_error(result)

            draft_id = result.get('media_id', 'unknown')
            self.logger.info(f"草稿创建成功，draft_id: {draft_id}")

            return {
                'success': True,
                'draft_id': draft_id,
                'message': '草稿创建成功'
            }

        except Exception as e:
            error_msg = f"创建草稿失败: {str(e)}"
            self.logger.error(error_msg)
            return {
                'success': False,
                'draft_id': None,
                'message': error_msg,
                'errors': [str(e)]
            }

    def handle_api_error(self, response_data: Dict):
        """处理API错误响应

        Args:
            response_data: API响应数据

        Raises:
            Exception: API返回错误时抛出异常
        """
        if 'errcode' in response_data:
            errcode = response_data['errcode']
            errmsg = response_data.get('errmsg', 'Unknown error')

            # 某些errcode为0表示成功
            if errcode != 0:
                error_msg = f"API调用失败 (errcode: {errcode}): {errmsg}"
                raise Exception(error_msg)

    def _get_content_type(self, filepath: str) -> str:
        """根据文件扩展名获取Content-Type

        Args:
            filepath: 文件路径

        Returns:
            Content-Type字符串
        """
        ext = os.path.splitext(filepath)[1].lower()
        content_types = {
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
            '.gif': 'image/gif',
            '.bmp': 'image/bmp',
            '.webp': 'image/webp'
        }
        return content_types.get(ext, 'application/octet-stream')

    def _extract_digest(self, content: str, max_length: int = 60) -> str:
        """从内容中提取摘要

        Args:
            content: 文章内容
            max_length: 最大长度

        Returns:
            摘要文本
        """
        from bs4 import BeautifulSoup

        try:
            # 从HTML中提取纯文本
            soup = BeautifulSoup(content, 'html.parser')
            text = soup.get_text()

            # 清理文本
            text = ' '.join(text.split())

            # 截取指定长度
            if len(text) <= max_length:
                return text
            else:
                return text[:max_length] + '...'

        except Exception:
            return "微信公众号文章"