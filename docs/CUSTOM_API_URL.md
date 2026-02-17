# 自定义 Anthropic API URL 配置指南

## 概述

系统现在支持自定义 Anthropic API URL，这对于以下场景非常有用：
- 使用代理服务访问 Anthropic API
- 使用自定义的 API 网关
- 在受限网络环境中访问 API

## 配置方法

### 1. 编辑 .env 文件

在 `.env` 文件中添加 `ANTHROPIC_API_URL` 配置：

```bash
# Anthropic API
ANTHROPIC_API_KEY=your_anthropic_api_key_here
ANTHROPIC_API_URL=https://your-custom-api-endpoint.com  # 可选
```

### 2. 常见配置示例

#### 使用代理服务

```bash
# 示例：使用代理服务
ANTHROPIC_API_URL=https://api-proxy.example.com/v1
```

#### 使用自定义网关

```bash
# 示例：使用自定义 API 网关
ANTHROPIC_API_URL=https://gateway.yourcompany.com/anthropic
```

#### 默认配置（不设置）

如果不设置 `ANTHROPIC_API_URL`，系统将使用 Anthropic 官方 API 端点：

```bash
# 默认使用官方 API
ANTHROPIC_API_KEY=your_anthropic_api_key_here
# ANTHROPIC_API_URL 不设置，使用默认值
```

## 技术实现

系统在以下文件中实现了自定义 URL 支持：

1. **src/config/secrets.py**
   - 添加了 `get_anthropic_url()` 函数
   - 从环境变量加载 `ANTHROPIC_API_URL`

2. **src/scoring/claude_client.py**
   - 在初始化 Anthropic 客户端时使用自定义 URL
   - 如果设置了 `ANTHROPIC_API_URL`，使用 `base_url` 参数

## 验证配置

运行系统时，日志会显示使用的 API 端点：

```bash
# 使用自定义 URL 时的日志
INFO | Initialized ClaudeClient with model claude-3-5-sonnet-20241022 and custom URL https://your-custom-api-endpoint.com

# 使用默认 URL 时的日志
INFO | Initialized ClaudeClient with model claude-3-5-sonnet-20241022
```

## 故障排除

### 1. 连接失败

如果遇到连接失败错误：

```bash
# 检查 URL 是否正确
echo $ANTHROPIC_API_URL

# 测试 URL 是否可访问
curl -I $ANTHROPIC_API_URL
```

### 2. 认证失败

确保自定义端点支持 Anthropic API 的认证方式：

```bash
# 检查 API 密钥是否正确
echo $ANTHROPIC_API_KEY
```

### 3. 代理问题

如果使用代理，确保代理服务器正常运行：

```bash
# 检查代理状态
curl -I https://your-proxy-server.com/health
```

## 安全建议

1. **不要在代码中硬编码 API URL**
   - 始终使用环境变量
   - 不要将 `.env` 文件提交到版本控制

2. **使用 HTTPS**
   - 确保自定义 URL 使用 HTTPS 协议
   - 避免在不安全的网络中传输 API 密钥

3. **验证代理服务**
   - 确保代理服务可信
   - 定期更新代理服务的安全证书

## 示例：完整配置

```bash
# .env 文件示例

# Anthropic API（使用代理）
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxxxxxxx
ANTHROPIC_API_URL=https://api-proxy.example.com/v1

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

## 支持

如有问题，请查看：
- 系统日志：`data/logs/app.log`
- 配置文件：`.env`
- 源代码：`src/config/secrets.py` 和 `src/scoring/claude_client.py`
