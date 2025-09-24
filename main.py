#!/usr/bin/env python3
"""
AutoMD - Markdown到微信公众号发布工具
"""
import sys
import argparse
from pathlib import Path
from src.config.config_manager import ConfigManager
from src.file_processor.file_processor import FileProcessor
from src.content_converter.content_converter import ContentConverter
from src.wechat_api.wechat_client import WeChatAPIClient
from src.utils.logger import setup_logger
from cover_config import get_cover_for_title, get_cover_for_content

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='AutoMD - Markdown到微信公众号发布工具')
    parser.add_argument('file_path', help='要处理的Markdown文件路径(.md)')
    parser.add_argument('--title', help='文章标题(可选，会从文件中提取)')
    parser.add_argument('--cover', default='/mnt/www/blog/cc.jpg',
                        help='封面图片路径(默认:/mnt/www/blog/cc.jpg)')

    args = parser.parse_args()

    # 设置日志
    logger = setup_logger()

    try:
        # 初始化各个组件
        config_manager = ConfigManager()
        file_processor = FileProcessor()
        content_converter = ContentConverter()
        wechat_client = WeChatAPIClient(config_manager)

        # 处理文件
        logger.info(f"开始处理文件: {args.file_path}")
        content = file_processor.read_file(args.file_path)

        # 转换格式
        logger.info("转换Markdown为HTML格式")
        wechat_content = content_converter.convert_to_wechat(content, args.file_path)

        # 确定标题和封面
        title = args.title or file_processor.extract_title(content, args.file_path)
        cover_image = args.cover

        # 智能选择封面图片
        if not args.cover or args.cover == config_manager.default_cover_image:
            # 首先根据标题选择
            smart_cover = get_cover_for_title(title)
            if not smart_cover:
                # 然后根据内容选择
                smart_cover = get_cover_for_content(content)

            if smart_cover:
                cover_image = smart_cover  # 直接使用文件名，让API从素材库获取
                logger.info(f"智能选择封面: {smart_cover}")
            else:
                logger.info("使用默认封面")

        # 上传到微信公众号
        logger.info("上传到微信公众号草稿箱")
        result = wechat_client.create_draft(title, wechat_content, cover_image)

        if result['success']:
            logger.info(f"上传成功! 草稿ID: {result['draft_id']}")
            print(f"✅ 文章已成功上传到微信公众号草稿箱")
            print(f"📄 标题: {title}")
            print(f"🆔 草稿ID: {result['draft_id']}")
        else:
            logger.error(f"上传失败: {result['message']}")
            print(f"❌ 上传失败: {result['message']}")
            sys.exit(1)

    except Exception as e:
        logger.error(f"程序执行失败: {str(e)}")
        print(f"❌ 程序执行失败: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()