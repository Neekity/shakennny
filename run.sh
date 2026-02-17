#!/bin/bash

echo "=== 技术新闻策展系统 - 简化启动脚本 ==="
echo ""
echo "注意：如果遇到网络问题，请确保网络连接正常"
echo ""

# 检查是否已有虚拟环境
if [ -d "venv" ]; then
    echo "✓ 虚拟环境已存在"
else
    echo "创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
echo "激活虚拟环境..."
source venv/bin/activate

# 检查是否已配置环境变量
if [ ! -f ".env" ]; then
    echo ""
    echo "⚠️  未找到 .env 文件"
    echo "请先配置环境变量："
    echo "  cp .env.example .env"
    echo "  然后编辑 .env 文件，填入你的 API 密钥"
    echo ""
    exit 1
fi

# 检查数据库是否已初始化
if [ ! -f "data/tech_news.db" ]; then
    echo ""
    echo "初始化数据库..."
    python scripts/init_db.py
    if [ $? -eq 0 ]; then
        echo "✓ 数据库初始化成功"
    else
        echo "✗ 数据库初始化失败"
        echo "请检查依赖是否已安装"
        exit 1
    fi
fi

# 运行系统
echo ""
echo "启动系统..."
python src/main.py

echo ""
echo "=== 运行完成 ==="
