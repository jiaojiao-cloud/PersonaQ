#!/bin/bash

# RAG 知识库问答系统 - 启动脚本

echo "=========================================="
echo "  RAG 个人知识库问答系统"
echo "=========================================="
echo ""

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到 Python 3"
    echo "请先安装 Python 3.9 或更高版本"
    exit 1
fi

echo "✓ Python 版本: $(python3 --version)"

# 检查是否在项目目录
if [ ! -f "app.py" ]; then
    echo "❌ 错误: 请在项目根目录运行此脚本"
    exit 1
fi

# 检查 .env 文件
if [ ! -f ".env" ]; then
    echo "⚠️  警告: 未找到 .env 文件"
    echo "正在从 .env.example 创建 .env..."
    cp .env.example .env
    echo "✓ 已创建 .env 文件"
    echo ""
    echo "⚠️  请编辑 .env 文件，设置您的 ANTHROPIC_API_KEY"
    echo "然后重新运行此脚本"
    exit 1
fi

# 检查 API Key
if grep -q "your_api_key_here" .env; then
    echo "⚠️  警告: 请在 .env 文件中设置真实的 ANTHROPIC_API_KEY"
    echo ""
    echo "获取 API Key: https://console.anthropic.com/"
    exit 1
fi

# 检查依赖
echo ""
echo "检查依赖..."
if ! python3 -c "import streamlit" &> /dev/null; then
    echo "⚠️  未安装依赖，正在安装..."
    pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "❌ 依赖安装失败"
        exit 1
    fi
    echo "✓ 依赖安装完成"
else
    echo "✓ 依赖已安装"
fi

# 创建数据目录
mkdir -p data/uploads data/vector_db

echo ""
echo "=========================================="
echo "  启动应用..."
echo "=========================================="
echo ""
echo "应用将在浏览器中自动打开"
echo "地址: http://localhost:8501"
echo ""
echo "按 Ctrl+C 停止应用"
echo ""

# 启动 Streamlit
streamlit run app.py
