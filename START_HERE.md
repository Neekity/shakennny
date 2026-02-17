# 技术新闻策展系统 - 完整启动指南

## ✅ 已完成的工作

1. **项目结构** - 完整的目录结构和文件
2. **核心组件** - 所有 Python 模块已实现
3. **配置文件** - YAML 配置和环境变量模板
4. **数据库** - SQLite 数据库已初始化
5. **自定义 API URL** - 支持自定义 Anthropic API 端点

## 🚀 快速启动步骤

### 1. 安装依赖

由于网络问题，建议分批安装依赖：

```bash
# 激活虚拟环境
source venv/bin/activate

# 核心依赖
pip install python-dotenv pydantic pyyaml

# API 客户端
pip install httpx tweepy anthropic praw

# 内容处理
pip install feedparser beautifulsoup4 rapidfuzz

# 工具库
pip install tenacity loguru

# 测试库（可选）
pip install pytest pytest-cov pytest-asyncio

# 内容抓取（可选，可能需要编译工具）
pip install trafilatura
```

### 2. 配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件
nano .env
```

在 `.env` 文件中填入以下配置：

```bash
# Anthropic API
ANTHROPIC_API_KEY=your_anthropic_api_key_here
ANTHROPIC_API_URL=https://api.anthropic.com  # 可选：自定义 API 端点

# Twitter/X API
TWITTER_API_KEY=your_twitter_api_key_here
TWITTER_API_SECRET=your_twitter_api_secret_here
TWITTER_ACCESS_TOKEN=your_twitter_access_token_here
TWITTER_ACCESS_SECRET=your_twitter_access_secret_here

# Reddit API
REDDIT_CLIENT_ID=your_reddit_client_id_here
REDDIT_CLIENT_SECRET=your_reddit_client_secret_here
REDDIT_USER_AGENT=tech-news-curator/1.0

# Configuration
LOG_LEVEL=INFO
DATABASE_PATH=data/tech_news.db
```

### 3. 数据库已初始化 ✅

数据库已成功初始化在 `data/tech_news.db`

如需重新初始化：
```bash
python3 scripts/init_db.py
```

### 4. 运行系统

```bash
# 激活虚拟环境
source venv/bin/activate

# 运行系统
python src/main.py
```

或使用启动脚本：
```bash
chmod +x run.sh
./run.sh
```

## 📋 API 密钥获取

### Anthropic API
1. 访问 https://console.anthropic.com/
2. 创建账号并获取 API 密钥
3. 如需使用代理，配置 `ANTHROPIC_API_URL`

### Twitter/X API
1. 访问 https://developer.twitter.com/
2. 创建应用并获取 API 密钥
3. 需要 API Key, API Secret, Access Token, Access Secret

### Reddit API
1. 访问 https://www.reddit.com/prefs/apps
2. 创建应用（script 类型）
3. 获取 Client ID 和 Client Secret

## 🔧 自定义配置

### 修改内容源

编辑 `config/sources.yaml` 来添加或修改内容源：

```yaml
sources:
  - name: your_custom_source
    type: rss
    enabled: true
    config:
      feed_url: https://your-blog.com/feed.xml
      max_items: 10
```

### 修改评分标准

编辑 `config/config.yaml` 来调整评分标准：

```yaml
scoring:
  model: claude-3-5-sonnet-20241022
  batch_size: 10
  min_score: 70  # 最低分数阈值
  cache_days: 7
```

### 修改发布设置

编辑 `config/config.yaml` 来调整发布设置：

```yaml
publishing:
  top_n: 8  # 每天发布的文章数量
  max_per_source: 3  # 每个来源最多文章数
```

## 📊 系统工作流程

1. **抓取** - 从 HackerNews、Reddit、Dev.to、RSS 抓取文章
2. **标准化** - 统一文章格式
3. **去重** - 移除重复文章
4. **增强** - 抓取完整文章内容
5. **评分** - 使用 Claude AI 评分（0-100）
6. **选择** - 选择得分最高的文章
7. **生成** - 生成 Twitter/X 推文串
8. **发布** - 发布到 X/Twitter

## 📁 项目结构

```
tech-news-curator/
├── config/              # 配置文件
│   ├── config.yaml      # 主配置
│   ├── sources.yaml     # 内容源配置
│   └── prompts.yaml     # AI 提示词
├── src/                 # 源代码
│   ├── config/          # 配置加载
│   ├── fetchers/        # 内容抓取
│   ├── processors/      # 数据处理
│   ├── scoring/         # AI 评分
│   ├── storage/         # 数据存储
│   ├── publishers/      # 内容发布
│   ├── orchestrator/    # 流程编排
│   └── utils/           # 工具函数
├── scripts/             # 脚本
│   └── init_db.py       # 数据库初始化
├── data/                # 数据和日志
│   ├── tech_news.db     # SQLite 数据库
│   └── logs/            # 日志文件
├── docs/                # 文档
│   └── CUSTOM_API_URL.md  # 自定义 API URL 指南
├── .env                 # 环境变量（需创建）
├── .env.example         # 环境变量模板
├── requirements.txt     # Python 依赖
├── setup.sh             # 安装脚本
├── run.sh               # 运行脚本
├── README.md            # 项目文档
└── QUICKSTART.md        # 快速启动指南
```

## 🐛 故障排除

### 网络代理问题

如果遇到 `ProxyError` 错误：

```bash
# 临时禁用代理
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY

# 然后重新安装依赖
pip install -r requirements.txt
```

### lxml 编译失败

如果 `trafilatura` 安装失败：

```bash
# macOS
brew install libxml2 libxslt
pip install lxml

# 或跳过 trafilatura（系统仍可运行，但内容抓取功能受限）
```

### Python 版本问题

推荐使用 Python 3.11。如果使用 Python 3.13，某些依赖可能不兼容。

### 数据库错误

如果遇到数据库错误，重新初始化：

```bash
rm data/tech_news.db
python3 scripts/init_db.py
```

## 💰 成本估算

- **Claude API**: 约 $10-15/月（每天 100 篇文章）
- **Twitter API**: 免费（基础版）
- **Reddit API**: 免费
- **GitHub Actions**: 免费（公开仓库）

## 📈 部署到 GitHub Actions

1. 将代码推送到 GitHub
2. 在仓库设置中添加 Secrets
3. 启用 GitHub Actions
4. 系统将每天 UTC 9:00 自动运行

详见 `.github/workflows/daily_curation.yml`

## 📚 相关文档

- `README.md` - 完整项目文档
- `QUICKSTART.md` - 快速启动指南
- `docs/CUSTOM_API_URL.md` - 自定义 API URL 配置指南
- `data/logs/app.log` - 运行日志

## 🎯 下一步

1. ✅ 数据库已初始化
2. ⏳ 安装 Python 依赖
3. ⏳ 配置 API 密钥
4. ⏳ 测试运行系统
5. ⏳ 部署到 GitHub Actions

## 💡 提示

- 首次运行建议先测试，不要立即发布到 Twitter
- 查看日志文件了解系统运行状态：`tail -f data/logs/app.log`
- 可以修改配置文件来自定义系统行为
- 使用 `ANTHROPIC_API_URL` 配置代理访问 Anthropic API

## 📞 支持

如有问题，请查看：
- 日志文件：`data/logs/app.log`
- 配置文件：`config/*.yaml`
- 环境变量：`.env`

祝你使用愉快！🚀
