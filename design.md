# 微信公众号文章自动化发布系统详细设计

## 系统架构

### 整体架构设计
```
用户输入文件 -> 文件解析器 -> 格式转换器 -> 微信API客户端 -> 公众号草稿箱
     |              |             |              |
     v              v             v              v
  md/html文件    文档结构化    微信样式化      API调用
```

## 核心模块设计

### 1. 文件处理模块 (FileProcessor)
**功能**: 读取和解析输入文件
- `read_file(filepath)`: 读取Markdown或HTML文件
- `detect_file_type(filepath)`: 自动检测文件类型
- `validate_file(content)`: 验证文件内容合法性

### 2. 格式转换模块 (ContentConverter)
**功能**: 将原始内容转换为微信公众号样式
- `markdown_to_wechat(content)`: Markdown转微信格式
- `html_to_wechat(content)`: HTML转微信格式
- `apply_wechat_styles(content)`: 应用微信公众号样式规范
- `process_images(content)`: 处理图片链接和样式
- `format_code_blocks(content)`: 格式化代码块

### 3. 微信API客户端模块 (WeChatAPIClient)
**功能**: 与微信公众号API交互
- `__init__()`: 从环境变量读取认证信息
- `get_access_token()`: 获取访问令牌
- `upload_media(filepath)`: 上传媒体文件(封面图)
- `create_draft(title, content, thumb_media_id)`: 创建草稿
- `handle_api_error(response)`: 处理API错误

### 4. 配置管理模块 (ConfigManager)
**功能**: 管理系统配置和环境变量
- `load_env_vars()`: 加载环境变量
- `validate_config()`: 验证配置完整性
- `get_wechat_credentials()`: 获取微信认证信息

### 5. 日志管理模块 (LogManager)
**功能**: 记录系统运行日志
- `setup_logger()`: 初始化日志器
- `log_info/warning/error()`: 不同级别日志记录

## 数据流设计

### 输入数据格式
```python
{
    "file_path": "string",      # 输入文件路径
    "title": "string",          # 文章标题(可选，从文件提取)
    "cover_image": "string"     # 封面图路径(默认:/mnt/www/blog/cc.jpg)
}
```

### 输出数据格式
```python
{
    "success": "boolean",       # 操作是否成功
    "draft_id": "string",       # 草稿ID(成功时)
    "message": "string",        # 状态消息
    "errors": ["string"]        # 错误信息列表
}
```

## API设计

### 微信公众号API调用
1. **获取Access Token**
   - URL: `https://api.weixin.qq.com/cgi-bin/token`
   - 参数: grant_type, appid, secret

2. **上传临时素材**
   - URL: `https://api.weixin.qq.com/cgi-bin/media/upload`
   - 方法: POST multipart/form-data

3. **新增草稿**
   - URL: `https://api.weixin.qq.com/cgi-bin/draft/add`
   - 方法: POST JSON

## 样式转换规则

### Markdown到微信转换
- 标题: 使用微信公众号标题样式
- 段落: 适配微信行间距和字体大小
- 代码块: 添加背景色和边框样式
- 列表: 转换为微信支持的列表格式
- 图片: 处理为微信兼容的img标签

### HTML到微信转换
- 清理不支持的CSS样式
- 转换字体和颜色为微信兼容格式
- 优化表格显示
- 处理响应式图片

## 错误处理机制

### API错误处理
- Token过期: 自动重新获取
- 网络超时: 重试机制(最多3次)
- 文件上传失败: 记录错误并继续处理文本

### 文件处理错误
- 文件不存在: 提示用户检查路径
- 格式不支持: 列出支持的格式
- 编码错误: 尝试多种编码方式

## 性能优化策略

### 1. 缓存机制
- Access Token缓存(有效期内复用)
- 样式模板缓存

### 2. 异步处理
- 文件读取和网络请求异步执行
- 批量处理时并发上传

### 3. 资源管理
- 及时释放文件句柄
- 限制并发请求数量