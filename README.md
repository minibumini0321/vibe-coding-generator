# Vibe Coding 打卡生成器

一个优雅的每日编程打卡内容生成器，采用新拟物主义设计风格，帮助记录 Claude Code 编程之旅。

## 功能特点

- 📝 **三段式内容结构**：今日行动、实操收获、学习感悟
- 🎨 **新拟物主义 UI**：柔和阴影、舒适配色、流畅动画
- 📊 **实时字数统计**：140字限制，进度条可视化
- 🤖 **智能建议**：一键生成内容模板
- 📋 **一键复制**：快速分享到社交平台
- 💾 **本地存储**：自动保存草稿和历史记录
- 📱 **响应式设计**：完美适配移动端

## 部署到 Cloudflare Pages

### 方法一：通过 GitHub 部署

1. Fork 或上传代码到 GitHub 仓库
2. 登录 [Cloudflare Dashboard](https://dash.cloudflare.com/)
3. 进入 Pages → 创建项目 → 连接 GitHub
4. 选择仓库，使用以下配置：
   - 构建命令：留空（静态项目无需构建）
   - 构建输出目录：`/`
5. 点击部署

### 方法二：直接上传部署

1. 登录 [Cloudflare Pages](https://pages.cloudflare.com/)
2. 创建项目 → 上传资产
3. 将项目文件夹拖拽上传
4. 完成部署

### 自定义域名

1. 在项目设置中添加自定义域名
2. 按照提示配置 DNS 记录
3. 等待 SSL 证书生成

## 本地开发

```bash
# 方式一：Python HTTP Server
python3 -m http.server 8080

# 方式二：Node.js HTTP Server
npx http-server -p 8080

# 方式三：VS Code Live Server 插件
# 安装 Live Server 插件后右键 index.html 选择 Open with Live Server
```

## 技术栈

- 纯前端实现（HTML + CSS + JavaScript）
- 无需后端服务器
- 无需数据库
- 无需构建工具

## 使用说明

1. 填写今日编程活动的三个维度
2. 实时查看字数统计，确保在140字以内
3. 点击"生成打卡"创建格式化内容
4. 点击"复制"一键复制到剪贴板
5. 配图可自行截图 Claude Code 工作界面

## License

MIT