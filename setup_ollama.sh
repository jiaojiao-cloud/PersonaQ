#!/bin/bash

# Ollama 快速设置脚本

echo "=========================================="
echo "  Ollama 快速设置"
echo "=========================================="
echo ""

# 检查操作系统
OS="$(uname -s)"
case "${OS}" in
    Linux*)     PLATFORM=Linux;;
    Darwin*)    PLATFORM=Mac;;
    *)          PLATFORM="UNKNOWN:${OS}"
esac

echo "检测到系统: $PLATFORM"
echo ""

# 检查 Ollama 是否已安装
if command -v ollama &> /dev/null; then
    echo "✓ Ollama 已安装"
    ollama --version
else
    echo "⚠️  Ollama 未安装"
    echo ""
    echo "正在安装 Ollama..."

    if [ "$PLATFORM" = "Mac" ] || [ "$PLATFORM" = "Linux" ]; then
        curl -fsSL https://ollama.com/install.sh | sh
        if [ $? -eq 0 ]; then
            echo "✓ Ollama 安装成功"
        else
            echo "❌ Ollama 安装失败"
            echo "请手动访问 https://ollama.com/ 下载安装"
            exit 1
        fi
    else
        echo "请访问 https://ollama.com/ 下载适合您系统的安装包"
        exit 1
    fi
fi

echo ""
echo "=========================================="
echo "  启动 Ollama 服务"
echo "=========================================="
echo ""

# 检查 Ollama 是否正在运行
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "✓ Ollama 服务已在运行"
else
    echo "启动 Ollama 服务..."
    ollama serve > /dev/null 2>&1 &
    sleep 3

    if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo "✓ Ollama 服务启动成功"
    else
        echo "❌ Ollama 服务启动失败"
        echo "请手动运行: ollama serve"
        exit 1
    fi
fi

echo ""
echo "=========================================="
echo "  下载模型"
echo "=========================================="
echo ""

# 检查是否已有模型
if ollama list | grep -q "llama3.2"; then
    echo "✓ llama3.2 模型已存在"
else
    echo "正在下载 llama3.2 模型（约 2GB）..."
    echo "这可能需要几分钟时间，请耐心等待..."
    ollama pull llama3.2

    if [ $? -eq 0 ]; then
        echo "✓ 模型下载成功"
    else
        echo "❌ 模型下载失败"
        echo "请检查网络连接或手动运行: ollama pull llama3.2"
        exit 1
    fi
fi

echo ""
echo "=========================================="
echo "  测试模型"
echo "=========================================="
echo ""

echo "测试 Ollama API..."
response=$(curl -s http://localhost:11434/api/generate -d '{
  "model": "llama3.2",
  "prompt": "Say hello in Chinese",
  "stream": false
}')

if [ $? -eq 0 ]; then
    echo "✓ API 测试成功"
    echo ""
    echo "已安装的模型:"
    ollama list
else
    echo "❌ API 测试失败"
    exit 1
fi

echo ""
echo "=========================================="
echo "  配置完成！"
echo "=========================================="
echo ""
echo "✓ Ollama 服务运行中: http://localhost:11434"
echo "✓ 模型已就绪: llama3.2"
echo ""
echo "下一步:"
echo "1. 运行应用: streamlit run app.py"
echo "2. 或使用启动脚本: ./start.sh"
echo ""
echo "提示:"
echo "- 保持 Ollama 服务运行"
echo "- 如需停止: pkill ollama"
echo "- 查看日志: tail -f ~/.ollama/logs/server.log"
echo ""
