import re
import os
import markdown
from bs4 import BeautifulSoup
from pathlib import Path
from typing import Dict

class ContentConverter:
    """内容转换器，负责将文档转换为微信公众号格式"""

    def __init__(self):
        """初始化转换器"""
        from src.utils.logger import setup_logger
        self.logger = setup_logger('content_converter')

        # 微信公众号样式配置
        self.wechat_styles = {
            'h2': 'font-size: 20px; font-weight: bold; color: #fff; margin: 20px 0 15px 0; padding: 12px 15px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 8px; box-shadow: 0 2px 10px rgba(102, 126, 234, 0.3);',
            'h3': 'font-size: 18px; font-weight: bold; color: #2c3e50; margin: 18px 0 12px 0; padding: 8px 12px; background: #f8f9fa; border-left: 4px solid #3498db; border-radius: 0 6px 6px 0;',
            'h4': 'font-size: 16px; font-weight: bold; color: #1565c0; margin: 16px 0 8px 0; padding: 8px 12px; background: #e3f2fd; border-radius: 6px; border-left: 3px solid #2196f3;',
            'p': 'font-size: 16px; line-height: 1.8; color: #333; margin: 12px 0; text-indent: 0; letter-spacing: 0.5px; text-align: justify;',
            'strong': 'font-weight: bold; color: #333;',
            'em': 'font-style: italic; color: #8e44ad;',
            'code': 'font-family: "SF Mono", Monaco, "Cascadia Code", "Roboto Mono", Consolas, "Courier New", monospace; font-size: 14px; background: #f8f9fa; color: #e74c3c; padding: 2px 6px; border-radius: 4px; border: 1px solid #e9ecef;',
            'pre': 'background: #f8f9fa; padding: 15px; border-radius: 8px; overflow-x: auto; margin: 15px 0; border: 1px solid #e9ecef; font-size: 14px;',
            'blockquote': 'border-left: 4px solid #3498db; margin: 20px 0; padding: 15px 20px; background: #f8f9fa; color: #555; font-style: italic; border-radius: 0 8px 8px 0;',
            'ul': 'margin: 15px 0; padding-left: 0; list-style: none;',
            'ol': 'margin: 15px 0; padding-left: 0; list-style: none; counter-reset: item;',
            'li': 'margin: 8px 0; line-height: 1.6; position: relative; padding-left: 20px; text-indent: 0;',
            'table': 'width: 100%; border-collapse: collapse; margin: 20px 0; font-size: 14px;',
            'th': 'background: #3498db; color: white; padding: 12px 8px; text-align: left; font-weight: bold;',
            'td': 'border: 1px solid #ddd; padding: 12px 8px; background: #fff;',
            'tr': 'border-bottom: 1px solid #eee;',
            'img': 'width: 100%; height: auto; display: block; margin: 15px 0;',
            'a': 'color: #3498db; text-decoration: none;',
            'hr': 'border: none; height: 1px; background: linear-gradient(to right, transparent, #bdc3c7, transparent); margin: 30px 0;',
            'div': 'margin: 10px 0; text-indent: 0;'
        }

        # 整体容器样式 - 去掉边框和内边距，最大化利用空间
        self.container_style = 'max-width: 100%; margin: 0; padding: 0; background: #fff;'

    def convert_to_wechat(self, content: str, filepath: str, wechat_client=None) -> str:
        """将内容转换为微信公众号格式

        Args:
            content: 文件内容
            filepath: 文件路径或URL
            wechat_client: 微信API客户端，用于上传图片

        Returns:
            微信公众号格式的HTML内容

        Raises:
            ValueError: 不支持的文件类型
        """
        if not content or not content.strip():
            return ""

        file_type = self._detect_file_type(filepath)

        # 区分URL和本地文件路径
        if self._is_url(filepath):
            # 对于URL，提取基础URL用于解析相对路径
            base_url = '/'.join(filepath.split('/')[:-1])
            source_dir = base_url
        else:
            source_dir = os.path.dirname(os.path.abspath(filepath))

        if file_type == "markdown":
            return self.markdown_to_wechat(content, source_dir, wechat_client)
        elif file_type == "html":
            return self.html_to_wechat(content, source_dir, wechat_client)
        else:
            raise ValueError(f"不支持的文件类型: {filepath}")

    def markdown_to_wechat(self, content: str, source_dir: str = None, wechat_client=None) -> str:
        """将Markdown转换为微信格式

        Args:
            content: Markdown内容
            source_dir: 源文件目录
            wechat_client: 微信API客户端

        Returns:
            微信格式的HTML
        """
        # 使用markdown库转换
        md = markdown.Markdown(
            extensions=['codehilite', 'tables', 'fenced_code'],
            extension_configs={
                'codehilite': {
                    'css_class': 'highlight'
                }
            }
        )

        html_content = md.convert(content)

        # 应用微信样式
        return self.apply_wechat_styles(html_content, source_dir, wechat_client)

    def html_to_wechat(self, content: str, source_dir: str = None, wechat_client=None) -> str:
        """将HTML转换为微信格式

        Args:
            content: HTML内容
            source_dir: 源文件目录
            wechat_client: 微信API客户端

        Returns:
            微信格式的HTML
        """
        # 清理HTML
        cleaned_html = self.clean_html_for_wechat(content)

        # 应用微信样式
        return self.apply_wechat_styles(cleaned_html, source_dir, wechat_client)

    def apply_wechat_styles(self, html_content: str, source_dir: str = None, wechat_client=None) -> str:
        """应用微信公众号样式

        Args:
            html_content: HTML内容
            source_dir: 源文件目录，用于查找图片
            wechat_client: 微信API客户端，用于上传图片

        Returns:
            应用样式后的HTML
        """
        soup = BeautifulSoup(html_content, 'html.parser')

        # 移除H1标题（微信公众号会自动显示文章标题）
        for h1 in soup.find_all('h1'):
            h1.decompose()

        # 为每个标签添加样式
        for tag_name, style in self.wechat_styles.items():
            tags = soup.find_all(tag_name)
            for tag in tags:
                existing_style = tag.get('style', '')
                if existing_style:
                    tag['style'] = f"{existing_style}; {style}"
                else:
                    tag['style'] = style

        # 处理特殊元素
        html_content = str(soup)
        html_content = self.process_images(html_content, source_dir, wechat_client)
        html_content = self.format_code_blocks(html_content)
        html_content = self.format_lists(html_content)
        html_content = self.format_tables(html_content)

        # 清理文本内容：去除多余空格、缩进和不必要的作者信息
        html_content = self.clean_text_content(html_content)

        # 给所有非图片元素添加内边距，让图片可以最大化利用空间
        html_content = self.apply_content_padding(html_content)

        # 用容器包装整个内容
        html_content = f'<div style="{self.container_style}">{html_content}</div>'

        return html_content

    def process_images(self, html_content: str, source_dir: str = None, wechat_client=None) -> str:
        """处理图片样式和链接

        Args:
            html_content: HTML内容
            source_dir: 源文件目录，用于查找相对路径的图片
            wechat_client: 微信API客户端，用于上传图片

        Returns:
            处理后的HTML
        """
        import os
        from pathlib import Path

        soup = BeautifulSoup(html_content, 'html.parser')

        for img in soup.find_all('img'):
            # 获取图片源路径
            src = img.get('src', '')
            if src and source_dir and wechat_client:
                # 构建完整的图片路径
                if self._is_url(src):
                    # 已经是绝对URL
                    img_path = self._download_image(src)
                elif not os.path.isabs(src):
                    # 相对路径
                    if self._is_url(source_dir):
                        # source_dir是URL，构建绝对URL然后下载
                        full_url = source_dir + '/' + src.lstrip('/')
                        img_path = self._download_image(full_url)
                    else:
                        # source_dir是本地路径
                        img_path = os.path.join(source_dir, src)
                else:
                    img_path = src

                # 处理webp格式图片转换为jpg
                if img_path and img_path.lower().endswith('.webp') and os.path.exists(img_path):
                    # 转换WebP为JPG
                    jpg_path = self._convert_webp_to_jpg(img_path)
                    if jpg_path and os.path.exists(jpg_path):
                        img_path = jpg_path
                        self.logger.info(f"WebP转换为JPG成功: {jpg_path}")
                    else:
                        self.logger.warning(f"WebP图片转换失败: {img_path}")

                # 如果图片文件存在，尝试上传获取URL
                if os.path.exists(img_path):
                    try:
                        filename = os.path.basename(img_path)
                        self.logger.info(f"准备上传图文消息图片: {filename}")

                        # 上传图片获取URL
                        img_url = wechat_client.upload_image_for_article(img_path)

                        if img_url:
                            # 使用URL替换src
                            img['src'] = img_url
                            self.logger.info(f"图片 {filename} 上传成功，URL: {img_url}")
                        else:
                            self.logger.warning(f"图片 {filename} 上传失败，保持原始路径")
                    except Exception as e:
                        self.logger.error(f"上传图片 {src} 失败: {str(e)}")
                else:
                    self.logger.warning(f"图片文件不存在: {img_path}")

            # 确保图片样式
            current_style = img.get('style', '')
            img_style = self.wechat_styles['img']
            if current_style:
                img['style'] = f"{current_style}; {img_style}"
            else:
                img['style'] = img_style

            # 确保alt属性存在
            if not img.get('alt'):
                img['alt'] = '图片'

        return str(soup)

    def clean_text_content(self, html_content: str) -> str:
        """清理文本内容：去除多余空格、缩进和不必要的作者信息

        Args:
            html_content: HTML内容

        Returns:
            清理后的HTML
        """
        soup = BeautifulSoup(html_content, 'html.parser')

        # 查找并移除包含"作者："的元素
        for element in soup.find_all(['div', 'p', 'span']):
            if element.get_text() and '作者：' in element.get_text():
                text_content = element.get_text().strip()
                # 如果是纯作者信息且内容较短，移除整个元素
                if text_content.startswith('作者：') and len(text_content) < 100:
                    element.decompose()

        # 清理所有段落和div的文本内容
        for tag in soup.find_all(['p', 'div', 'span']):
            # 处理包含单一文本的标签
            if tag.string:
                # 去除行首空格和缩进
                cleaned = tag.string.strip()
                if cleaned != tag.string:
                    tag.string = cleaned
            else:
                # 处理包含多个文本节点和HTML标签的复杂结构
                from bs4 import NavigableString
                for content in tag.contents:
                    if isinstance(content, NavigableString):
                        # 清理每个文本节点的前导和尾随空格
                        cleaned_text = content.strip()
                        if cleaned_text != content.string:
                            content.replace_with(cleaned_text)

                # 进一步清理整个标签的格式，移除多余的换行和空格
                if tag.get_text():
                    # 重新格式化内部HTML，移除多余空格但保留HTML结构
                    inner_html = str(tag)
                    # 移除HTML标签之间的多余空格和换行
                    import re
                    # 移除标签内容开头和结尾的空白字符
                    inner_html = re.sub(r'>(\s+)', '>', inner_html)
                    inner_html = re.sub(r'(\s+)<', '<', inner_html)
                    # 替换原标签
                    new_soup = BeautifulSoup(inner_html, 'html.parser')
                    if new_soup.contents:
                        tag.replace_with(new_soup.contents[0])

        return str(soup)

    def apply_content_padding(self, html_content: str) -> str:
        """为非图片元素添加内边距，让图片可以最大化利用空间

        Args:
            html_content: HTML内容

        Returns:
            处理后的HTML
        """
        soup = BeautifulSoup(html_content, 'html.parser')

        # 找到所有顶级非img元素
        for element in soup.find_all(recursive=False):
            if element.name != 'img':
                # 为非图片元素添加水平内边距
                current_style = element.get('style', '')
                padding_style = 'padding-left: 15px; padding-right: 15px;'
                if current_style:
                    element['style'] = f"{current_style}; {padding_style}"
                else:
                    element['style'] = padding_style

        return str(soup)

    def format_code_blocks(self, html_content: str) -> str:
        """格式化代码块样式

        Args:
            html_content: HTML内容

        Returns:
            格式化后的HTML
        """
        soup = BeautifulSoup(html_content, 'html.parser')

        # 处理代码块
        for pre in soup.find_all('pre'):
            current_style = pre.get('style', '')
            pre_style = self.wechat_styles['pre']
            if current_style:
                pre['style'] = f"{current_style}; {pre_style}"
            else:
                pre['style'] = pre_style

            # 处理pre中的code标签
            for code in pre.find_all('code'):
                code_style = 'font-family: Consolas, Monaco, monospace; font-size: 12px;'
                code['style'] = code_style

        return str(soup)

    def format_lists(self, html_content: str) -> str:
        """格式化列表样式

        Args:
            html_content: HTML内容

        Returns:
            格式化后的HTML
        """
        soup = BeautifulSoup(html_content, 'html.parser')

        # 处理无序列表
        for ul in soup.find_all('ul'):
            for i, li in enumerate(ul.find_all('li')):
                # 添加项目符号
                if li.string:
                    li.string = f"• {li.get_text()}"
                else:
                    # 如果li包含其他元素，在开头插入符号
                    bullet_span = soup.new_tag('span')
                    bullet_span.string = '• '
                    li.insert(0, bullet_span)

        # 处理有序列表
        for ol in soup.find_all('ol'):
            for i, li in enumerate(ol.find_all('li'), 1):
                # 添加数字编号
                if li.string:
                    li.string = f"{i}. {li.get_text()}"
                else:
                    # 如果li包含其他元素，在开头插入编号
                    number_span = soup.new_tag('span')
                    number_span.string = f'{i}. '
                    li.insert(0, number_span)

        return str(soup)

    def format_tables(self, html_content: str) -> str:
        """格式化表格样式

        Args:
            html_content: HTML内容

        Returns:
            格式化后的HTML
        """
        soup = BeautifulSoup(html_content, 'html.parser')

        for table in soup.find_all('table'):
            # 确保表格有边框和样式
            current_style = table.get('style', '')
            table_style = self.wechat_styles.get('table', '')
            if current_style:
                table['style'] = f"{current_style}; {table_style}"
            else:
                table['style'] = table_style

            # 处理表头
            for th in table.find_all('th'):
                th_style = self.wechat_styles.get('th', '')
                th['style'] = th_style

            # 处理表格单元格
            for td in table.find_all('td'):
                td_style = self.wechat_styles.get('td', '')
                td['style'] = td_style

            # 处理表格行
            for tr in table.find_all('tr'):
                tr_style = self.wechat_styles.get('tr', '')
                tr['style'] = tr_style

        return str(soup)

    def clean_html_for_wechat(self, html_content: str) -> str:
        """清理HTML，移除微信不支持的标签和属性

        Args:
            html_content: 原始HTML内容

        Returns:
            清理后的HTML
        """
        soup = BeautifulSoup(html_content, 'html.parser')

        # 移除完整的HTML文档结构标签，只保留body内容
        if soup.html:
            # 如果有body标签，只保留body内的内容
            body = soup.find('body')
            if body:
                soup = BeautifulSoup(str(body), 'html.parser')
                # 移除body标签本身，只保留内容
                soup = BeautifulSoup(''.join(str(content) for content in soup.body.contents), 'html.parser')
            else:
                # 移除html, head标签
                for tag in ['html', 'head', 'meta', 'title']:
                    for element in soup.find_all(tag):
                        element.decompose()

        # 移除不支持的标签
        unsupported_tags = ['script', 'style', 'iframe', 'object', 'embed', 'form', 'input', 'button', 'nav', 'aside', 'footer', 'header']
        for tag_name in unsupported_tags:
            for tag in soup.find_all(tag_name):
                tag.decompose()

        # 移除不支持的属性
        unsupported_attrs = ['class', 'id', 'onclick', 'onload', 'onerror', 'data-*']
        for tag in soup.find_all():
            attrs_to_remove = []
            for attr in tag.attrs:
                if attr in unsupported_attrs or attr.startswith('data-'):
                    attrs_to_remove.append(attr)
            for attr in attrs_to_remove:
                del tag[attr]

        # 清理空的div标签
        for div in soup.find_all('div'):
            if not div.get_text().strip() and not div.find_all(['img', 'video', 'audio']):
                div.decompose()

        return str(soup)

    def _is_url(self, path: str) -> bool:
        """检查是否为URL"""
        return path.startswith(('http://', 'https://'))

    def _download_image(self, url: str) -> str:
        """下载图片到pic目录

        Args:
            url: 图片URL

        Returns:
            本地文件路径
        """
        import requests
        import os
        from urllib.parse import urlparse

        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()

            # 从URL获取文件扩展名
            parsed = urlparse(url)
            filename = os.path.basename(parsed.path)
            if not filename or '.' not in filename:
                filename = 'downloaded_image.jpg'

            # 确保pic目录存在
            pic_dir = os.path.join(os.getcwd(), 'pic')
            os.makedirs(pic_dir, exist_ok=True)

            # 创建本地文件路径
            local_path = os.path.join(pic_dir, filename)

            with open(local_path, 'wb') as f:
                f.write(response.content)

            self.logger.info(f"图片下载成功: {url} -> {local_path}")
            return local_path

        except Exception as e:
            self.logger.error(f"下载图片失败: {url}, 错误: {str(e)}")
            return url  # 返回原URL作为fallback

    def _convert_webp_to_jpg(self, webp_path: str) -> str:
        """将WebP格式转换为JPG格式

        Args:
            webp_path: WebP文件路径

        Returns:
            JPG文件路径，转换失败返回None
        """
        try:
            from PIL import Image
            import os

            # 确保pic目录存在
            pic_dir = os.path.join(os.getcwd(), 'pic')
            os.makedirs(pic_dir, exist_ok=True)

            # 生成JPG文件路径，确保在pic目录中
            webp_filename = os.path.basename(webp_path)
            jpg_filename = webp_filename.rsplit('.', 1)[0] + '.jpg'
            jpg_path = os.path.join(pic_dir, jpg_filename)

            # 打开WebP文件并转换为JPG
            with Image.open(webp_path) as img:
                # 转换为RGB（JPG不支持透明度）
                if img.mode in ('RGBA', 'LA', 'P'):
                    rgb_img = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    rgb_img.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
                    img = rgb_img

                # 保存为JPG到pic目录
                img.save(jpg_path, 'JPEG', quality=90)

            self.logger.info(f"WebP转JPG成功: {webp_path} -> {jpg_path}")
            return jpg_path

        except ImportError:
            self.logger.warning("PIL库未安装，无法转换WebP格式，请安装: pip install Pillow")
            return None
        except Exception as e:
            self.logger.error(f"WebP转换失败: {str(e)}")
            return None

    def _detect_file_type(self, filepath: str) -> str:
        """检测文件类型

        Args:
            filepath: 文件路径

        Returns:
            文件类型
        """
        file_ext = Path(filepath).suffix.lower()

        if file_ext in ['.md', '.markdown']:
            return "markdown"
        elif file_ext in ['.html', '.htm']:
            return "html"
        else:
            return "unknown"