# Ollama 安装和配置指南

本项目默认使用 Ollama 作为 LLM 后端，完全免费且无需 API Key。

## 什么是 Ollama？

Ollama 是一个本地运行大语言模型的工具，支持多种开源模型：
- Llama 3.2 (推荐)
- Mistral
- Qwen
- Gemma
- 等等...

## 安装 Ollama

### macOS

```bash
# 方法 1: 使用安装脚本
curl -fsSL https://ollama.com/install.sh | sh

# 方法 2: 使用 Homebrew
brew install ollama

# 方法 3: 下载安装包
# 访问 https://ollama.com/download 下载 .dmg 文件
```

### Linux

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

### Windows

访问 https://ollama.com/download 下载 Windows 安装包

## 启动 Ollama

安装完成后，启动 Ollama 服务：

```bash
ollama serve
```

服务将在 `http://localhost:11434` 运行。

**提示**:
- 首次启动可能需要几秒钟
- 保持此终端窗口打开
- 或者在后台运行：`ollama serve &`

## 下载模型

### 推荐模型

**1. Llama 3.2 (推荐)**
```bash
ollama pull llama3.2
```
- 大小: ~2GB
- 性能: 优秀
- 中文支持: 好

**2. Qwen 2.5**
```bash
ollama pull qwen2.5:7b
```
- 大小: ~4GB
- 性能: 优秀
- 中文支持: 极好（阿里巴巴出品）

**3. Mistral**
```bash
ollama pull mistral
```
- 大小: ~4GB
- 性能: 优秀
- 中文支持: 一般

### 查看已下载的模型

```bash
ollama list
```

### 测试模型

```bash
ollama run llama3.2
```

输入测试问题，按 Ctrl+D 退出。

## 配置项目

### 1. 编辑 .env 文件

```bash
cd knowledge-base-rag
nano .env
```

确保以下配置：

```env
# 使用 Ollama
USE_OLLAMA=True
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2

# 其他配置保持不变
```

### 2. 更换模型

如果想使用其他模型，修改 `OLLAMA_MODEL`：

```env
# 使用 Qwen
OLLAMA_MODEL=qwen2.5:7b

# 使用 Mistral
OLLAMA_MODEL=mistral
```

## 验证配置

### 1. 检查 Ollama 服务

```bash
curl http://localhost:11434/api/tags
```

应该返回已安装的模型列表。

### 2. 测试 API

```bash
curl http://localhost:11434/api/generate -d '{
  "model": "llama3.2",
  "prompt": "你好",
  "stream": false
}'
```

### 3. 运行应用

```bash
streamlit run app.py
```

在侧边栏应该看到 "✓ Ollama 已连接 (llama3.2)"。

## 常见问题

### Q: Ollama 启动失败

**A**: 检查端口是否被占用：
```bash
lsof -i :11434
```

如果被占用，终止进程或更换端口：
```env
OLLAMA_BASE_URL=http://localhost:11435
```

### Q: 模型下载很慢

**A**:
1. 检查网络连接
2. 使用镜像站（如有）
3. 尝试小一点的模型

### Q: 内存不足

**A**:
- Llama 3.2 需要约 4GB RAM
- 如果内存不足，使用更小的模型：
  ```bash
  ollama pull llama3.2:1b  # 1B 参数版本
  ```

### Q: 回答质量不好

**A**:
1. 尝试更大的模型（如 qwen2.5:7b）
2. 调整 prompt（在 src/llm_handler.py 中）
3. 增加检索的文档数量（修改 TOP_K）

### Q: 想切换回 Claude API

**A**: 编辑 .env：
```env
USE_OLLAMA=False
ANTHROPIC_API_KEY=your_api_key
```

然后安装 anthropic：
```bash
pip install anthropic
```

## 性能对比

| 模型 | 大小 | 速度 | 中文质量 | 推荐场景 |
|------|------|------|----------|---------|
| llama3.2 | 2GB | 快 | 好 | 日常使用 |
| qwen2.5:7b | 4GB | 中 | 极好 | 中文优先 |
| mistral | 4GB | 中 | 一般 | 英文优先 |
| llama3.2:1b | 1GB | 极快 | 一般 | 低配置机器 |

## 高级配置

### 1. 调整模型参数

在 `src/llm_handler.py` 的 `_call_ollama` 方法中：

```python
payload = {
    "model": self.model,
    "prompt": prompt,
    "stream": False,
    "options": {
        "num_predict": self.max_tokens,
        "temperature": 0.7,      # 创造性 (0-1)
        "top_p": 0.9,            # 采样参数
        "top_k": 40              # 采样参数
    }
}
```

### 2. 使用 GPU 加速

如果有 NVIDIA GPU：

```bash
# 检查 GPU 是否可用
nvidia-smi

# Ollama 会自动使用 GPU
ollama serve
```

### 3. 自定义模型

创建 Modelfile：

```bash
FROM llama3.2

PARAMETER temperature 0.5
PARAMETER top_p 0.9

SYSTEM """
你是一个专业的文档问答助手...
"""
```

创建模型：
```bash
ollama create my-rag-model -f Modelfile
```

使用：
```env
OLLAMA_MODEL=my-rag-model
```

## 资源链接

- Ollama 官网: https://ollama.com/
- 模型库: https://ollama.com/library
- GitHub: https://github.com/ollama/ollama
- 文档: https://github.com/ollama/ollama/blob/main/docs/api.md

## 故障排除

### 日志查看

```bash
# macOS/Linux
tail -f ~/.ollama/logs/server.log

# 或查看应用日志
streamlit run app.py --logger.level=debug
```

### 重置 Ollama

```bash
# 停止服务
pkill ollama

# 删除模型（可选）
rm -rf ~/.ollama/models

# 重新启动
ollama serve
```

## 下一步

配置完成后：
1. 运行应用：`streamlit run app.py`
2. 上传测试文档
3. 尝试提问
4. 查看来源引用

祝使用愉快！
