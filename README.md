# 微信公众号文章自动化发布系统

将Markdown或HTML文件自动转换为微信公众号格式并发布到草稿箱的工具，支持图片自动上传和智能排版优化。

## ✨ 核心功能

### 📄 文件格式支持
- **Markdown文件** (.md, .markdown) - 完整语法支持
- **HTML文件** (.html, .htm) - 自动清理和优化

### 🎨 专业排版优化
- **渐变标题**: H2标题使用紫色渐变背景+白字+阴影
- **层次分明**: H3浅灰背景+蓝色左边框，H4浅蓝背景
- **全屏布局**: 去掉边框和内边距，最大化利用显示空间
- **智能内边距**: 文字内容保持15px左右边距，图片占满全宽
- **文本清理**: 自动去除多余空格、缩进和作者信息
- **黑色粗体**: 使用专业黑色粗体，提升阅读体验

### 🖼️ 智能图片处理 (重要更新)
- **URL直接处理**: 支持直接处理网络URL，无需下载到本地文件
- **图文消息图片API**: 使用专用uploadimg接口，获取微信服务器URL
- **WebP格式支持**: 自动检测并转换WebP为JPG格式，完美兼容微信
- **全屏显示**: 图片宽度100%，无边框，无阴影，充分利用公众号宽度
- **完美兼容**: 图片在微信公众号草稿箱和发布后都能正常显示
- **智能替换**: 自动替换HTML中的相对路径图片为微信URL
- **编码优化**: 智能检测网页编码，完美支持中文内容

### 🎯 智能封面选择
- **CC文章检测**: 自动识别CC相关文章，使用CC.jpg作为封面
- **素材库优先**: 优先从素材库获取已有封面图片
- **永久素材**: 封面使用永久素材media_id，确保长期有效

## 快速开始

### 1. 环境准备

设置以下环境变量：
```bash
export WECHAT_APPID="your_wechat_appid"
export WECHAT_APP_SECRET="your_wechat_app_secret"
export WECHAT_GH_ID="your_wechat_gh_id"
```

可选配置：
```bash
export DEFAULT_COVER_IMAGE="/path/to/your/cover.jpg"  # 默认: /mnt/www/blog/cc.jpg
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 使用示例

```bash
# 基本使用 - Markdown文件
python main.py article.md

# HTML文件自动处理图片
python main.py article.html --title "AI编程的L1-L5，你在哪个级别？"

# 直接处理网络URL（新功能）
python main.py "https://example.com/article.html" --title "文章标题"

# 指定自定义封面
python main.py article.md --cover "/path/to/custom-cover.jpg"
```

### 4. 图片上传工具

单独的图片上传工具位于 `./picup` 目录：
```bash
cd picup
python upload_image.py /path/to/image.jpg
```

## 项目结构

```
auto/
├── src/                          # 核心源码
│   ├── config/                   # 配置管理
│   ├── file_processor/           # 文件处理
│   ├── content_converter/        # 内容转换（支持图片处理）
│   ├── wechat_api/              # 微信API（永久素材上传）
│   └── utils/                   # 工具函数
├── picup/                       # 独立图片上传工具
├── tests/                       # 完整测试套件（46个用例）
├── main.py                      # 主程序入口
├── cover_config.py              # 智能封面配置
└── requirements.txt             # Python依赖
```

## 🚀 技术亮点

### 微信API集成
- **永久素材上传**: 图片上传为永久素材，不会过期
- **分页搜索优化**: 智能搜索素材库，支持大量素材
- **Token自动管理**: Access Token缓存和自动刷新
- **错误重试机制**: 网络异常自动重试，最多3次

### 图片处理流程
1. **智能识别**: 自动识别本地文件和网络URL
2. **编码检测**: 优化网页编码处理，完美支持中文
3. **图片下载**: 自动下载网络图片到临时文件
4. **格式转换**: WebP自动转JPG（微信完全兼容）
5. **智能上传**: 使用专用uploadimg接口获取微信URL
6. **文本清理**: 去除多余空格、缩进和作者信息

### 排版优化
- **H1标题移除**: 避免与公众号标题重复
- **渐变背景**: H2使用紫色渐变+白字
- **层级背景**: H3/H4不同背景色区分
- **整体边框**: 圆角卡片式布局
- **文本对齐**: 两端对齐，无首行缩进

## 📋 使用场景

### 实际案例
- **AI编程文章**: 直接处理URL《AI编程的L1-L5》，自动下载11张WebP图片并转换为JPG
- **技术博客转换**: HTML博客文章一键转换为公众号格式，完美支持中文编码
- **Markdown写作**: 本地Markdown文件直接发布到公众号，智能清理格式

### 支持的内容元素
- ✅ 标题层级 (H1-H6)
- ✅ 段落、粗体、斜体
- ✅ 代码块和行内代码
- ✅ 有序/无序列表
- ✅ 引用块
- ✅ 图片自动处理
- ✅ 表格格式化
- ✅ 链接保持

## 🧪 测试与质量

- **TDD开发**: 测试驱动开发模式
- **46个测试用例**: 覆盖所有核心功能
- **持续集成**: 所有测试必须通过
- **错误处理**: 完善的异常捕获和日志

```bash
# 运行所有测试
PYTHONPATH=. pytest tests/ -v

# 运行特定测试
PYTHONPATH=. pytest tests/test_wechat_client.py -v
```

## 📝 开发文档

项目包含完整的开发文档：
- `need.md` - 详细需求分析
- `design.md` - 系统设计方案
- `plan.md` - 开发计划和里程碑
- `log.md` - 开发过程记录

## 许可证

MIT License - 开源免费使用