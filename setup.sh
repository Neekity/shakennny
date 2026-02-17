#!/bin/bash

echo "=== 技术新闻策展系统 - 安装脚本 ==="
echo ""

# 1. 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv venv
fi

# 2. 激活虚拟环境
echo "激活虚拟环境..."
source venv/bin/activate

# 3. 升级 pip
echo "升级 pip..."
pip install --upgrade pip

# 4. 安装依赖（分批安装以避免网络问题）
echo "安装核心依赖..."
pip install python-dotenv pydantic pyyaml || echo "警告: 部分依赖安装失败"

echo "安装 API 客户端..."
pip install httpx tweepy anthropic praw || echo "警告: 部分依赖安装失败"

echo "安装内容处理库..."
pip install feedparser beautifulsoup4 rapidfuzz || echo "警告: 部分依赖安装失败"

echo "安装工具库..."
pip install tenacity loguru || echo "警告: 部分依赖安装失败"

echo "安装测试库..."
pip install pytest pytest-cov pytest-asyncio || echo "警告: 部分依赖安装失败"

# 注意：trafilatura 依赖 lxml，可能需要单独安装
echo "尝试安装 trafilatura（可能需要编译工具）..."
pip install trafilatura || echo "警告: trafilatura 安装失败，内容抓取功能可能受限"

echo ""
echo "=== 安装完成 ==="
echo ""
echo "下一步："
echo "1. 配置环境变量: cp .env.example .env && nano .env"
echo "2. 初始化数据库: python scripts/init_db.py"
echo "3. 运行系统: python src/main.py"
