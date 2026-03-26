# 迁移指南：从 Claude API 到 Ollama

本项目已更新为支持 **Ollama 本地模型**，无需 API Key 即可使用！

## 主要变更

### ✅ 优势

1. **完全免费** - 无需付费 API Key
2. **数据隐私** - 所有数据本地处理
3. **无网络依赖** - 离线可用
4. **无限使用** - 没有调用次数限制
5. **可定制** - 可以微调和自定义模型

### 🔧 技术变更

| 组件 | 之前 | 现在 |
|------|------|------|
| LLM 后端 | Claude API (必需) | Ollama (默认) 或 Claude API (可选) |
| API Key | 必需 | 可选（仅 Claude API 需要） |
| 网络依赖 | 必需 | 可选 |
| 成本 | 按使用付费 | 免费 |

## 快速开始

### 方法 1: 自动设置（推荐）

```bash
cd ~/knowledge-base-rag
./setup_ollama.sh
```

这个脚本会自动：
1. 安装 Ollama
2. 启动服务
3. 下载 llama3.2 模型
4. 测试配置

### 方法 2: 手动设置

#### 1. 安装 Ollama

**macOS/Linux:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

**Windows:**
访问 https://ollama.com/download

#### 2. 启动服务

```bash
ollama serve
```

#### 3. 下载模型

```bash
ollama pull llama3.2
```

#### 4. 运行应用

```bash
streamlit run app.py
```

## 配置说明

### .env 文件

默认配置（使用 Ollama）：
```env
USE_OLLAMA=True
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
```

切换到 Claude API：
```env
USE_OLLAMA=False
ANTHROPIC_API_KEY=your_api_key_here
```

## 推荐模型

### 1. Llama 3.2（默认）
```bash
ollama pull llama3.2
```
- **大小**: ~2GB
- **性能**: 优秀
- **中文**: 好
- **推荐**: ⭐⭐⭐⭐⭐

### 2. Qwen 2.5（中文优化）
```bash
ollama pull qwen2.5:7b
```
- **大小**: ~4GB
- **性能**: 优秀
- **中文**: 极好
- **推荐**: ⭐⭐⭐⭐⭐（中文用户）

### 3. Mistral
```bash
ollama pull mistral
```
- **大小**: ~4GB
- **性能**: 优秀
- **中文**: 一般
- **推荐**: ⭐⭐⭐⭐（英文用户）

## 性能对比

### Ollama vs Claude API

| 指标 | Ollama (llama3.2) | Claude API |
|------|------------------|------------|
| 成本 | 免费 | 付费 |
| 速度 | 中等（取决于硬件） | 快 |
| 质量 | 好 | 极好 |
| 隐私 | 完全本地 | 数据上传 |
| 限制 | 无 | 有速率限制 |

### 硬件要求

| 模型 | 最小 RAM | 推荐 RAM | GPU |
|------|---------|---------|-----|
| llama3.2 | 4GB | 8GB | 可选 |
| qwen2.5:7b | 6GB | 16GB | 推荐 |
| llama3.2:1b | 2GB | 4GB | 不需要 |

## 常见问题

### Q: 可以同时支持两种后端吗？

A: 可以！通过修改 `.env` 中的 `USE_OLLAMA` 参数随时切换。

### Q: Ollama 回答质量如何？

A:
- 对于大多数文档问答场景，Ollama (llama3.2/qwen2.5) 的质量足够好
- 如需最高质量，可切换到 Claude API
- 建议先尝试 Ollama，不满意再考虑 Claude

### Q: 需要 GPU 吗？

A: 不需要，但有 GPU 会更快。Ollama 会自动使用可用的 GPU。

### Q: 模型下载失败怎么办？

A:
1. 检查网络连接
2. 尝试使用代理
3. 使用更小的模型：`ollama pull llama3.2:1b`

### Q: 内存不足怎么办？

A: 使用更小的模型：
```bash
ollama pull llama3.2:1b  # 仅需 2GB RAM
```

### Q: 想恢复使用 Claude API

A: 修改 `.env`：
```env
USE_OLLAMA=False
ANTHROPIC_API_KEY=your_key
```

## 文件变更说明

### 修改的文件

1. **src/llm_handler.py**
   - 添加 Ollama 支持
   - 保留 Claude API 支持
   - 自动后端切换

2. **config/settings.py**
   - 添加 Ollama 配置项
   - `use_ollama`, `ollama_base_url`, `ollama_model`

3. **app.py**
   - 更新 LLM 初始化逻辑
   - 添加连接状态显示

4. **requirements.txt**
   - 添加 `requests` 依赖
   - `anthropic` 改为可选

5. **.env / .env.example**
   - 添加 Ollama 配置
   - 更新说明

### 新增的文件

1. **OLLAMA_SETUP.md** - Ollama 详细配置指南
2. **setup_ollama.sh** - 自动安装脚本
3. **MIGRATION_GUIDE.md** - 本文件

## 迁移步骤（从旧版本）

如果你已经在使用旧版本（仅支持 Claude API）：

### 1. 更新代码

```bash
cd ~/knowledge-base-rag
git pull  # 如果使用 git
# 或重新下载项目
```

### 2. 更新依赖

```bash
pip install -r requirements.txt
```

### 3. 更新配置

```bash
cp .env.example .env
# 编辑 .env，设置 USE_OLLAMA=True
```

### 4. 安装 Ollama

```bash
./setup_ollama.sh
```

### 5. 测试

```bash
streamlit run app.py
```

## 性能优化建议

### 1. 使用 GPU

如果有 NVIDIA GPU：
```bash
# 检查
nvidia-smi

# Ollama 会自动使用 GPU
```

### 2. 调整模型参数

编辑 `src/llm_handler.py` 的 `_call_ollama` 方法：
```python
"options": {
    "num_predict": self.max_tokens,
    "temperature": 0.7,  # 降低以获得更确定的答案
    "top_p": 0.9,
    "top_k": 40
}
```

### 3. 使用更大的模型

```bash
ollama pull qwen2.5:14b  # 更大更强
```

然后更新 `.env`：
```env
OLLAMA_MODEL=qwen2.5:14b
```

## 故障排除

### 问题 1: "无法连接到 Ollama 服务"

**解决方案**:
```bash
# 检查服务
curl http://localhost:11434/api/tags

# 如果失败，启动服务
ollama serve
```

### 问题 2: 回答质量不好

**解决方案**:
1. 尝试 qwen2.5 模型（中文更好）
2. 增加检索的文档数量（修改 `.env` 中的 `TOP_K`）
3. 调整相似度阈值（`SIMILARITY_THRESHOLD`）

### 问题 3: 速度太慢

**解决方案**:
1. 使用更小的模型：`llama3.2:1b`
2. 减少 `max_tokens`
3. 使用 GPU 加速

## 反馈和支持

如有问题：
1. 查看 `OLLAMA_SETUP.md` 详细文档
2. 访问 Ollama 官网：https://ollama.com/
3. 提交 Issue

## 总结

✅ **优点**:
- 完全免费
- 数据隐私
- 无限使用
- 易于设置

⚠️ **注意**:
- 需要一定的硬件资源（至少 4GB RAM）
- 回答质量略低于 Claude API（但对大多数场景足够）
- 首次下载模型需要时间

**建议**: 先尝试 Ollama，如果不满意再考虑付费的 Claude API。
