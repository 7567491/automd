#!/usr/bin/env python3
"""
调试图片显示问题
"""
import re
import requests
import json
from src.config.config_manager import ConfigManager
from src.wechat_api.wechat_client import WeChatAPIClient

def debug_latest_draft():
    """调试最新草稿的图片问题"""
    try:
        # 初始化配置和客户端
        config_manager = ConfigManager()
        client = WeChatAPIClient(config_manager)
        token = client.get_access_token()

        # 获取最新草稿
        url = f"{client.base_url}/cgi-bin/draft/batchget"
        params = {'access_token': token}
        data = {'offset': 0, 'count': 1, 'no_content': 0}

        response = requests.post(url, params=params, data=json.dumps(data),
                               headers={'Content-Type': 'application/json'}, timeout=30)
        result = response.json()

        if 'item' in result and len(result['item']) > 0:
            latest_draft = result['item'][0]
            content = latest_draft['content']['news_item'][0]

            print(f"标题: {content['title']}")
            print(f"封面设置: show_cover_pic = {content.get('show_cover_pic', 'N/A')}")
            print(f"封面媒体ID: {content.get('thumb_media_id', 'N/A')[:50]}...")

            # 分析内容中的图片
            html_content = content['content']
            img_pattern = r'<img[^>]*src=["\']([^"\']*)["\'][^>]*>'
            images = re.findall(img_pattern, html_content)

            print(f"\n内容中图片标签数量: {len(images)}")
            for i, img_src in enumerate(images[:3]):  # 只显示前3个
                print(f"图片{i+1} src: {img_src[:70]}...")

            # 检查第一个图片标签的完整内容
            if images:
                first_img_match = re.search(r'<img[^>]*>', html_content)
                if first_img_match:
                    print(f"\n第一个图片标签完整内容:")
                    print(first_img_match.group(0))

            return True
        else:
            print("草稿箱中没有草稿")
            return False

    except Exception as e:
        print(f"调试失败: {str(e)}")
        return False

if __name__ == "__main__":
    debug_latest_draft()