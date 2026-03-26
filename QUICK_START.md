# 快速开始指南

## 🚀 5分钟快速部署

### 前提条件

- Python 3.9+
- 4GB+ RAM
- macOS / Linux / Windows

### 步骤 1: 安装依赖

```bash
cd ~/knowledge-base-rag
pip3 install -r requirements.txt
```

### 步骤 2: 设置 Ollama（一键完成）

```bash
./setup_ollama.sh
```

这个脚本会自动：
- ✅ 安装 Ollama
- ✅ 启动服务
- ✅ 下载 llama3.2 模型
- ✅ 测试配置

### 步骤 3: 启动应用

```bash
./start.sh
# 或
streamlit run app.py
```

应用将在浏览器中打开：http://localhost:8501

### 步骤 4: 使用

1. **上传文档** - 在侧边栏上传 TXT/Markdown 文件
2. **提问** - 在主界面输入问题
3. **查看答案** - 系统返回答案和来源引用

## 📖 使用示例

### 示例 1: 上传测试文档

```bash
# 项目自带测试文档
tests/sample_documents/python_basics.md
tests/sample_documents/machine_learning.txt
```

在 Streamlit 界面上传这些文档。

### 示例 2: 测试问答

上传文档后，尝试这些问题：

**Python 相关**:
- "什么是 Python 的列表推导式？"
- "如何在 Python 中读取文件？"
- "Python 的数据类型有哪些？"

**机器学习相关**:
- "什么是监督学习？"
- "机器学习的工作流程是什么？"
- "如何解决过拟合问题？"

**不相关问题**（测试检测）:
- "今天天气怎么样？"
- "如何使用 Django 框架？"

## 🔧 配置选项

### 使用 Ollama（默认，免费）

`.env` 文件：
```env
USE_OLLAMA=True
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
```

### 切换到 Claude API

1. 获取 API Key: https://console.anthropic.com/
2. 编辑 `.env`:
```env
USE_OLLAMA=False
ANTHROPIC_API_KEY=your_key_here
```
3. 安装依赖:
```bash
pip3 install anthropic
```

## 🎯 推荐模型

### Llama 3.2（默认）
```bash
ollama pull llama3.2
```
- 大小: 2GB
- 速度: 快
- 中文: 好
- 适合: 日常使用

### Qwen 2.5（中文优化）
```bash
ollama pull qwen2.5:7b
```
- 大小: 4GB
- 速度: 中
- 中文: 极好
- 适合: 中文文档

### 更小的模型（低配置）
```bash
ollama pull llama3.2:1b
```
- 大小: 1GB
- 速度: 极快
- 质量: 一般
- 适合: 低配置机器

切换模型：编辑 `.env` 中的 `OLLAMA_MODEL`

## 📊 性能调优

### 调整检索参数

编辑 `.env`:
```env
TOP_K=5                    # 检索文档数量（3-10）
SIMILARITY_THRESHOLD=0.5   # 相似度阈值（0.3-0.7）
CHUNK_SIZE=800            # 文本块大小（500-1500）
CHUNK_OVERLAP=200         # 重叠大小（100-300）
```

### 使用 GPU 加速

如果有 NVIDIA GPU，Ollama 会自动使用。检查：
```bash
nvidia-smi
```

## 🐛 常见问题

### Q: 无法连接到 Ollama

```bash
# 检查服务
curl http://localhost:11434/api/tags

# 启动服务
ollama serve
```

### Q: 模型未找到

```bash
# 查看已安装模型
ollama list

# 下载模型
ollama pull llama3.2
```

### Q: 内存不足

使用更小的模型：
```bash
ollama pull llama3.2:1b
```

### Q: 回答质量不好

1. 尝试更大的模型：`qwen2.5:7b`
2. 增加 `TOP_K` 值
3. 降低 `SIMILARITY_THRESHOLD`

## 📁 项目结构

```
knowledge-base-rag/
├── app.py              # Streamlit 应用
├── start.sh            # 启动脚本
├── setup_ollama.sh     # Ollama 安装脚本
├── config/             # 配置管理
├── src/                # 核心组件
├── tests/              # 测试文件
│   └── sample_documents/  # 测试文档
└── docs/               # 文档
```

## 🧪 运行测试

```bash
python tests/test_cases.py
```

测试包含 5 个场景：
1. 基础概念查询
2. 代码示例查询
3. 跨章节查询
4. 完全不相关问题
5. 相关领域但未覆盖

## 📚 进一步阅读

- **OLLAMA_SETUP.md** - Ollama 详细配置
- **MIGRATION_GUIDE.md** - 从 Claude API 迁移
- **docs/architecture.md** - 系统架构
- **README.md** - 完整说明

## 💡 使用技巧

### 1. 上传高质量文档
- 使用结构化的 Markdown
- 包含清晰的章节标题
- 避免大量重复内容

### 2. 提问技巧
- 使用文档中的关键词
- 问题清晰具体
- 避免过于宽泛的问题

### 3. 管理文档
- 定期清理无用文档
- 相关文档分组上传
- 避免重复上传

## 🎉 下一步

1. ✅ 上传你自己的文档
2. ✅ 尝试各种问题
3. ✅ 调整配置优化效果
4. ✅ 探索不同的模型

## 📞 获取帮助

- 查看文档目录下的其他指南
- 检查日志：`streamlit run app.py --logger.level=debug`
- Ollama 官网：https://ollama.com/

祝使用愉快！🚀
