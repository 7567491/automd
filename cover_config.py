#!/usr/bin/env python3
"""
封面图片配置规则
"""

# 固定封面配置
FIXED_COVERS = {
    # 文章类型关键词 -> 素材库中的文件名
    'cc': 'CC.jpg',
    'CC': 'CC.jpg',
    'cover': 'CC.jpg',
    # 可以添加更多规则
    # 'tech': 'tech_cover.jpg',
    # 'news': 'news_cover.jpg',
}

def get_cover_for_title(title: str) -> str:
    """根据文章标题获取对应的封面文件名

    Args:
        title: 文章标题

    Returns:
        封面文件名，如果没有匹配的返回None
    """
    title_lower = title.lower()

    for keyword, cover_file in FIXED_COVERS.items():
        if keyword.lower() in title_lower:
            return cover_file

    return None

def get_cover_for_content(content: str) -> str:
    """根据文章内容获取对应的封面文件名

    Args:
        content: 文章内容

    Returns:
        封面文件名，如果没有匹配的返回None
    """
    content_lower = content.lower()

    # 检查内容中是否包含CC相关关键词
    cc_keywords = ['cc', 'CC', 'Creative Commons', '知识共享']

    for keyword in cc_keywords:
        if keyword in content_lower:
            return 'CC.jpg'

    return None