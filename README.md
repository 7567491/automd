# AutoMD - Markdown到微信公众号发布工具

专注于Markdown文件转换并发布到微信公众号草稿箱的精简工具。

## ✨ 核心功能

### 📄 文件格式支持
- **仅支持Markdown文件** (.md, .markdown) - 标准语法支持
- **精简专注**: 移除HTML处理，专注Markdown转换

### 🔄 转换流程
- **标准转换**: 使用标准markdown库转换为HTML
- **语法支持**: 标题、段落、列表、代码块、表格、链接
- **自动提取**: 从Markdown内容或文件名提取文章标题
- **微信发布**: 转换后直接上传到微信公众号草稿箱

## 🎯 支持的Markdown语法

- ✅ 标题 (H1-H6)
- ✅ 段落文本
- ✅ **粗体** 和 *斜体*
- ✅ `内联代码`
- ✅ 代码块
- ✅ 有序/无序列表
- ✅ 表格
- ✅ [链接](https://example.com)

## 快速开始

### 1. 环境准备

设置微信公众号API凭据：
```bash
export WECHAT_APPID="your_wechat_appid"
export WECHAT_APP_SECRET="your_wechat_app_secret"
export WECHAT_GH_ID="your_wechat_gh_id"
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 使用方法

```bash
# 基本使用
python main.py article.md

# 指定标题
python main.py article.md --title "自定义文章标题"

# 指定封面图片
python main.py article.md --cover "/path/to/cover.jpg"
```

## 项目结构

```
automd/
├── src/                          # 核心源码
│   ├── config/                   # 配置管理
│   ├── file_processor/           # Markdown文件处理
│   ├── content_converter/        # Markdown转HTML转换
│   ├── wechat_api/              # 微信API客户端
│   └── utils/                   # 日志工具
├── tests/                       # 测试套件（27个用例）
├── main.py                      # 主程序入口
├── cover_config.py              # 封面配置
├── need.md                      # 需求文档
├── design.md                    # 设计文档
├── plan.md                      # 开发计划
├── log.md                       # 开发日志
└── requirements.txt             # Python依赖
```

## 🚀 技术特点

### 精简架构
- **代码量减少75%**: 从800行精简到230行
- **专注功能**: 仅处理Markdown到HTML转换
- **高质量**: TDD开发，27个测试用例全覆盖

### 微信API集成
- **Token管理**: 自动获取和缓存Access Token
- **草稿上传**: 直接创建到微信公众号草稿箱
- **封面支持**: 支持本地封面图片上传
- **错误处理**: 完善的错误处理和重试机制

## 📋 使用示例

### 创建Markdown文件

```markdown
# 文章标题

这是一个段落。

## 二级标题

- 列表项1
- 列表项2

**粗体文本** 和 *斜体文本*

### 代码示例

```python
def hello():
    print("Hello, AutoMD!")
```

| 列1 | 列2 |
|-----|-----|
| 数据1 | 数据2 |
```

### 发布到微信

```bash
python main.py example.md
```

输出示例：
```
✅ 文章已成功上传到微信公众号草稿箱
📄 标题: 文章标题
🆔 草稿ID: xxxxx
```

## 🧪 测试与开发

### 运行测试

```bash
# 运行所有测试
python3 -m pytest tests/ -v

# 运行FileProcessor测试
python3 -m pytest tests/test_file_processor_simplified.py -v

# 运行ContentConverter测试
python3 -m pytest tests/test_content_converter_simplified.py -v
```

### TDD开发流程

项目采用测试驱动开发(TDD):
1. **红色阶段**: 编写失败的测试用例
2. **绿色阶段**: 编写最小代码通过测试
3. **重构阶段**: 优化代码质量
4. **文档记录**: 记录开发过程

## 📚 项目文档

- `need.md` - 需求文档：项目目标和功能需求
- `design.md` - 设计文档：系统架构和技术设计
- `plan.md` - 计划文档：开发阶段和任务计划
- `log.md` - 日志文档：详细的开发过程记录

## 🔄 重构历程

AutoMD是从复杂的HTML+Markdown处理系统重构而来：

- **重构前**: 支持HTML和Markdown、复杂样式处理、图片下载转换
- **重构后**: 仅支持Markdown、标准HTML输出、保留微信API功能
- **代码精简**: 总代码量减少75%，提升维护性
- **功能专注**: 专注于MD到微信发布的核心需求

## 许可证

MIT License - 开源免费使用