# 个人知识库问答系统 (RAG)

基于检索增强生成（RAG）技术的智能知识库问答系统，帮助您快速检索和利用积累的文档。

## 功能特性

- ✅ **文档上传**: 支持 TXT 和 Markdown 格式
- ✅ **自动向量化**: 智能分块和嵌入生成
- ✅ **自然语言问答**: 基于文档内容回答问题
- ✅ **来源引用**: 标注答案来自哪个文档的哪个部分
- ✅ **不相关问题识别**: 如实告知文档中没有答案的情况

## 技术栈

- **后端**: Python 3.9+
- **LLM**: Ollama (本地模型) 或 Claude API (可选)
- **嵌入模型**: sentence-transformers/all-MiniLM-L6-v2
- **向量数据库**: ChromaDB
- **Web 框架**: Streamlit
- **文档处理**: LangChain

## 快速开始

### 1. 克隆项目

```bash
git clone <repository-url>
cd knowledge-base-rag
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置 LLM 后端

**选项 A: 使用 Ollama（推荐，无需 API Key）**

1. 安装 Ollama：
   ```bash
   # macOS/Linux
   curl -fsSL https://ollama.com/install.sh | sh

   # 或访问 https://ollama.com/ 下载安装
   ```

2. 启动 Ollama 服务：
   ```bash
   ollama serve
   ```

3. 下载模型：
   ```bash
   ollama pull llama3.2
   # 或其他模型: mistral, qwen, gemma 等
   ```

4. 配置 `.env`（默认已配置）：
   ```bash
   cp .env.example .env
   # .env 中已设置 USE_OLLAMA=True
   ```

**选项 B: 使用 Claude API**

1. 获取 API Key：访问 https://console.anthropic.com/

2. 编辑 `.env` 文件：
   ```
   USE_OLLAMA=False
   ANTHROPIC_API_KEY=your_actual_api_key_here
   ```

3. 安装 anthropic 包：
   ```bash
   pip install anthropic
   ```

### 4. 运行应用

```bash
streamlit run app.py
# 或使用启动脚本
./start.sh
```

应用将在浏览器中自动打开，默认地址：http://localhost:8501

## 使用方法

### 上传文档

1. 在侧边栏点击"选择文件"按钮
2. 选择一个或多个 TXT/Markdown 文件
3. 点击"上传文档"按钮
4. 等待文档处理完成

### 提问

1. 在主界面的输入框中输入您的问题
2. 点击"提交"按钮
3. 查看答案和来源引用

### 管理文档

- 在侧边栏查看已上传的文档列表
- 点击"删除"按钮可移除特定文档
- 查看数据库统计信息

## 项目结构

```
knowledge-base-rag/
├── app.py                      # Streamlit 主应用
├── config/
│   └── settings.py             # 配置管理
├── src/
│   ├── document_processor.py   # 文档处理
│   ├── embeddings.py           # 嵌入生成
│   ├── vector_store.py         # 向量数据库
│   ├── retriever.py            # 文档检索
│   ├── llm_handler.py          # LLM 交互
│   └── relevance_checker.py    # 相关性检测
├── data/
│   ├── uploads/                # 上传的文档
│   └── vector_db/              # 向量数据库
├── tests/
│   ├── test_cases.py           # 测试用例
│   └── sample_documents/       # 测试文档
└── docs/
    └── architecture.md         # 架构文档
```

## 架构说明

详见 [架构文档](docs/architecture.md)

## 测试

项目包含 5 个测试问答对，涵盖：

1. 基础概念查询
2. 代码示例查询
3. 跨章节综合查询
4. 完全不相关问题
5. 相关领域但文档未覆盖的问题

运行测试：

```bash
python tests/test_cases.py
```

## 常见问题

### Q: 支持哪些文档格式？

A: 目前支持 TXT 和 Markdown (.md) 格式。

### Q: 文档大小有限制吗？

A: 建议单个文档不超过 10MB，以确保处理速度。

### Q: 如何获取 Anthropic API Key？

A: 访问 [Anthropic Console](https://console.anthropic.com/) 注册并创建 API Key。

### Q: 嵌入模型需要 GPU 吗？

A: 不需要。我们使用的 all-MiniLM-L6-v2 模型在 CPU 上运行良好。

### Q: 数据存储在哪里？

A: 所有数据本地存储在 `data/` 目录中，不会上传到云端。

## 性能指标

- **文档处理速度**: ~1000 字符/秒
- **查询响应时间**: < 5 秒
- **嵌入生成**: ~50ms/文本块
- **支持文档数量**: 1000+ 文档

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

## 联系方式

如有问题，请提交 Issue 或联系维护者。
