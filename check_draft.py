#!/usr/bin/env python3
"""
检查微信公众号草稿箱最新草稿
"""
import requests
import json
import os
from src.config.config_manager import ConfigManager
from src.wechat_api.wechat_client import WeChatAPIClient

def get_latest_draft():
    """获取最新的草稿"""
    try:
        # 初始化配置和客户端
        config_manager = ConfigManager()
        client = WeChatAPIClient(config_manager)

        # 获取access_token
        token = client.get_access_token()

        # 获取草稿列表
        url = f"{client.base_url}/cgi-bin/draft/batchget"
        params = {
            'access_token': token
        }

        data = {
            'offset': 0,
            'count': 1,  # 只获取最新的一个
            'no_content': 0  # 包含内容
        }

        response = requests.post(
            url,
            params=params,
            data=json.dumps(data),
            headers={'Content-Type': 'application/json'},
            timeout=30
        )
        response.raise_for_status()

        result = response.json()
        print(f"API响应: {json.dumps(result, ensure_ascii=False, indent=2)}")

        if 'item' in result and len(result['item']) > 0:
            latest_draft = result['item'][0]
            content = latest_draft['content']['news_item'][0]

            print(f"\n最新草稿信息:")
            print(f"标题: {content['title']}")
            print(f"摘要: {content['digest']}")
            print(f"封面图片: {'有' if content.get('thumb_media_id') else '无'}")
            print(f"显示封面: {'是' if content.get('show_cover_pic', 0) == 1 else '否'}")

            # 检查内容中的图片
            html_content = content['content']
            print(f"\n内容长度: {len(html_content)} 字符")

            # 查找img标签
            import re
            img_pattern = r'<img[^>]*src=["\']([^"\']*)["\'][^>]*>'
            images = re.findall(img_pattern, html_content)
            print(f"内容中的图片数量: {len(images)}")

            for i, img_src in enumerate(images[:5]):  # 只显示前5个
                print(f"图片{i+1}: {img_src}")

            return content
        else:
            print("草稿箱中没有草稿")
            return None

    except Exception as e:
        print(f"获取草稿失败: {str(e)}")
        return None

if __name__ == "__main__":
    get_latest_draft()