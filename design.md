# AutoMD 详细设计文档

## 系统架构

### 精简架构设计
```
用户输入.md文件 -> 文件读取器 -> Markdown转换器 -> 微信API客户端 -> 公众号草稿箱
       |              |             |              |
       v              v             v              v
    Markdown文件    结构解析     HTML生成        API调用
```

## 核心模块设计

### 1. 文件处理模块 (FileProcessor)
**保留功能**:
- `read_file(filepath)`: 读取.md文件，支持UTF-8/GBK编码
- `extract_title(content)`: 从Markdown内容提取H1标题
- `validate_file(content)`: 验证Markdown文件合法性

**删除功能**: HTML文件处理、URL读取功能

### 2. 内容转换模块 (ContentConverter)
**保留功能**:
- `markdown_to_wechat(content)`: Markdown转换为HTML
- 使用标准markdown库进行转换
- 基础语法支持：标题、段落、列表、代码块、表格

**删除功能**:
- `html_to_wechat()` - HTML处理功能
- `apply_wechat_styles()` - 复杂样式应用
- `process_images()` - 图片下载和处理
- `clean_text_content()` - 文本深度清理
- URL图片处理、WebP转换等功能

### 3. 微信API客户端模块 (WeChatAPIClient)
**保留功能**:
- `get_access_token()`: 获取访问令牌
- `create_draft(title, content, cover)`: 创建草稿
- `upload_media(filepath)`: 上传封面图片
- `handle_api_error()`: API错误处理

**保留但简化**: 移除复杂的图片处理逻辑

### 4. 配置管理模块 (ConfigManager)
**完全保留**: 负责微信API凭证管理

### 5. 日志模块 (Logger)
**完全保留**: 记录处理过程和错误信息

## 数据流设计

### 简化的输入格式
```python
{
    "file_path": "string",     # .md文件路径
    "title": "string",         # 可选，默认从文件提取
    "cover_image": "string"    # 封面图本地路径
}
```

### 输出格式
```python
{
    "success": "boolean",      # 处理结果
    "draft_id": "string",      # 草稿ID
    "message": "string",       # 状态消息
    "errors": ["string"]       # 错误列表
}
```

## Markdown转换规则

### 支持的语法
- **标题**: H1-H6转换为对应HTML标签
- **段落**: 自动添加p标签
- **列表**: 有序/无序列表转换
- **代码**: 内联代码和代码块
- **表格**: Markdown表格转HTML表格
- **链接**: 自动转换为a标签
- **强调**: 粗体和斜体

### 不支持的功能
- 图片自动下载处理
- 复杂样式定制
- HTML标签清理
- 响应式布局优化

## 错误处理

### API错误
- Token过期：自动重新获取
- 上传失败：记录错误并终止
- 网络超时：最多重试3次

### 文件错误
- 文件不存在：提示用户确认路径
- 编码错误：尝试UTF-8和GBK编码
- Markdown格式错误：记录警告继续处理

## 性能优化

### 缓存策略
- Access Token缓存复用
- 避免重复文件读取

### 资源管理
- 及时关闭文件句柄
- 内存使用优化
- API调用频率控制

## 测试策略

### 单元测试
- 文件读取功能测试
- Markdown转换测试
- API调用模拟测试

### 集成测试
- 端到端流程测试
- 错误场景测试
- 性能基准测试