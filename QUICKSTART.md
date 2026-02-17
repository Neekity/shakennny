# 技术新闻策展系统 - 启动指南

## 系统概述

这是一个自动化的技术新闻策展系统，每天从多个来源（HackerNews、Reddit、Dev.to、RSS）收集技术文章，使用 Claude AI 进行评分，并自动发布到 X/Twitter。

## 快速启动

### 方法 1：使用安装脚本（推荐）

```bash
# 1. 赋予脚本执行权限
chmod +x setup.sh

# 2. 运行安装脚本
./setup.sh

# 3. 配置环境变量
cp .env.example .env
nano .env  # 或使用你喜欢的编辑器

# 4. 初始化数据库
source venv/bin/activate
python scripts/init_db.py

# 5. 运行系统
python src/main.py
```

### 方法 2：手动安装

如果遇到网络问题，可以手动安装：

```bash
# 1. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 2. 升级 pip
pip install --upgrade pip

# 3. 分批安装依赖（避免网络超时）
pip install python-dotenv pydantic pyyaml
pip install httpx tweepy anthropic praw
pip install feedparser beautifulsoup4 rapidfuzz
pip install tenacity loguru
pip install pytest pytest-cov pytest-asyncio

# 4. 可选：安装 trafilatura（用于内容抓取）
# 注意：这个包依赖 lxml，可能需要编译工具
pip install trafilatura

# 5. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填入你的 API 密钥

# 6. 初始化数据库
python scripts/init_db.py

# 7. 运行系统
python src/main.py
```

## 环境变量配置

编辑 `.env` 文件，填入以下 API 密钥：

```bash
# Anthropic API（用于 AI 评分）
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Twitter/X API（用于发布推文）
TWITTER_API_KEY=your_twitter_api_key_here
TWITTER_API_SECRET=your_twitter_api_secret_here
TWITTER_ACCESS_TOKEN=your_twitter_access_token_here
TWITTER_ACCESS_SECRET=your_twitter_access_secret_here

# Reddit API（用于抓取 Reddit 内容）
REDDIT_CLIENT_ID=your_reddit_client_id_here
REDDIT_CLIENT_SECRET=your_reddit_client_secret_here
REDDIT_USER_AGENT=tech-news-curator/1.0
```

### 如何获取 API 密钥

1. **Anthropic API**：访问 https://console.anthropic.com/
2. **Twitter API**：访问 https://developer.twitter.com/
3. **Reddit API**：访问 https://www.reddit.com/prefs/apps

## 配置文件

系统使用 YAML 配置文件，位于 `config/` 目录：

- `config.yaml` - 主配置文件
- `sources.yaml` - 内容源配置
- `prompts.yaml` - AI 提示词配置

你可以根据需要修改这些文件来自定义系统行为。

## 测试运行

在正式部署前，建议先测试运行：

```bash
# 激活虚拟环境
source venv/bin/activate

# 运行系统（会抓取文章、评分、但不会发布）
python src/main.py
```

查看日志文件：`data/logs/app.log`

## 部署到 GitHub Actions

1. 将代码推送到 GitHub
2. 在仓库设置中添加 Secrets：
   - `ANTHROPIC_API_KEY`
   - `TWITTER_API_KEY`
   - `TWITTER_API_SECRET`
   - `TWITTER_ACCESS_TOKEN`
   - `TWITTER_ACCESS_SECRET`
   - `REDDIT_CLIENT_ID`
   - `REDDIT_CLIENT_SECRET`
3. 启用 GitHub Actions
4. 系统将每天 UTC 9:00 自动运行

## 常见问题

### 1. 网络代理问题

如果遇到 `ProxyError` 错误：

```bash
# 临时禁用代理
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY

# 然后重新安装依赖
pip install -r requirements.txt
```

### 2. lxml 编译失败

如果 `trafilatura` 安装失败（依赖 lxml）：

```bash
# macOS
brew install libxml2 libxslt
pip install lxml

# Ubuntu/Debian
sudo apt-get install libxml2-dev libxslt-dev
pip install lxml
```

或者跳过 trafilatura，系统仍可运行（但内容抓取功能受限）。

### 3. Python 版本问题

推荐使用 Python 3.11。如果使用 Python 3.13，某些依赖可能不兼容。

```bash
# 使用 pyenv 安装 Python 3.11
pyenv install 3.11.7
pyenv local 3.11.7
```

## 成本估算

- **Claude API**：约 $10-15/月（每天 100 篇文章）
- **Twitter API**：免费（基础版）
- **Reddit API**：免费
- **GitHub Actions**：免费（公开仓库）

## 项目结构

```
tech-news-curator/
├── config/           # 配置文件
├── src/              # 源代码
│   ├── config/       # 配置加载
│   ├── fetchers/     # 内容抓取
│   ├── processors/   # 数据处理
│   ├── scoring/      # AI 评分
│   ├── storage/      # 数据存储
│   ├── publishers/   # 内容发布
│   ├── orchestrator/ # 流程编排
│   └── utils/        # 工具函数
├── scripts/          # 脚本
├── data/             # 数据库和日志
└── tests/            # 测试
```

## 支持

如有问题，请查看：
- README.md - 完整文档
- data/logs/app.log - 运行日志
- GitHub Issues - 报告问题

## 许可证

MIT License
