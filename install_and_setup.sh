#!/bin/bash

echo "=== 技术新闻策展系统 - 完整安装和启动脚本 ==="
echo ""

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
echo "激活虚拟环境..."
source venv/bin/activate

# 升级 pip
echo "升级 pip..."
pip install --upgrade pip

echo ""
echo "=== 开始安装依赖 ==="
echo ""

# 核心依赖
echo "1/7 安装核心依赖..."
pip install python-dotenv pydantic pyyaml
if [ $? -ne 0 ]; then
    echo "❌ 核心依赖安装失败"
    exit 1
fi
echo "✅ 核心依赖安装成功"

# API 客户端
echo "2/7 安装 API 客户端..."
pip install httpx tweepy anthropic praw
if [ $? -ne 0 ]; then
    echo "❌ API 客户端安装失败"
    exit 1
fi
echo "✅ API 客户端安装成功"

# 内容处理
echo "3/7 安装内容处理库..."
pip install feedparser beautifulsoup4 rapidfuzz
if [ $? -ne 0 ]; then
    echo "❌ 内容处理库安装失败"
    exit 1
fi
echo "✅ 内容处理库安装成功"

# 工具库
echo "4/7 安装工具库..."
pip install tenacity loguru
if [ $? -ne 0 ]; then
    echo "❌ 工具库安装失败"
    exit 1
fi
echo "✅ 工具库安装成功"

# 测试库
echo "5/7 安装测试库..."
pip install pytest pytest-cov pytest-asyncio
if [ $? -ne 0 ]; then
    echo "⚠️  测试库安装失败（可选）"
else
    echo "✅ 测试库安装成功"
fi

# trafilatura（可选）
echo "6/7 安装 trafilatura（内容抓取，可选）..."
pip install trafilatura
if [ $? -ne 0 ]; then
    echo "⚠️  trafilatura 安装失败（可选，系统仍可运行）"
else
    echo "✅ trafilatura 安装成功"
fi

echo ""
echo "=== 依赖安装完成 ==="
echo ""

# 检查环境变量
if [ ! -f ".env" ]; then
    echo "⚠️  未找到 .env 文件"
    echo "请运行以下命令配置环境变量："
    echo "  cp .env.example .env"
    echo "  nano .env"
    echo ""
    exit 1
fi

# 检查数据库
if [ ! -f "data/tech_news.db" ]; then
    echo "初始化数据库..."
    python3 scripts/init_db.py
    if [ $? -eq 0 ]; then
        echo "✅ 数据库初始化成功"
    else
        echo "❌ 数据库初始化失败"
        exit 1
    fi
else
    echo "✅ 数据库已存在"
fi

echo ""
echo "=== 系统准备就绪 ==="
echo ""
echo "运行系统："
echo "  python3 src/main.py"
echo ""
echo "或使用运行脚本："
echo "  ./run.sh"
echo ""
