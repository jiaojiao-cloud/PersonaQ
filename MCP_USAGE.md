# 使用 MCP CatPaw 运行 RAG 系统

## ✅ 系统已启动！

应用现在正在运行，使用 MCP 提供的 OpenAI 兼容接口。

**访问地址**: http://localhost:8501

## 🎯 当前配置

- **LLM 后端**: OpenAI-compatible API (MCP CatPaw)
- **Base URL**: http://localhost:8080/v1
- **API Key**: catpaw
- **模型**: gpt-3.5-turbo

## 📝 使用步骤

### 1. 打开浏览器

访问：http://localhost:8501

你应该看到"个人知识库问答系统"界面。

### 2. 检查连接状态

在侧边栏查看"🤖 LLM 状态"：
- ✓ 绿色 = MCP 服务已连接
- ✗ 红色 = MCP 服务未连接

**如果显示未连接**:
- 确保 MCP 服务运行在 http://localhost:8080
- 检查 MCP 配置是否正确

### 3. 上传测试文档

#### 方法 A: 使用项目自带的测试文档

1. 在侧边栏点击"选择文件"
2. 导航到项目目录：`~/knowledge-base-rag/tests/sample_documents/`
3. 选择以下文件：
   - `python_basics.md`
   - `machine_learning.txt`
4. 点击"上传文档"按钮
5. 等待处理完成（会显示进度条）

#### 方法 B: 上传你自己的文档

- 支持 TXT 和 Markdown 格式
- 可以批量上传多个文件
- 文件会自动分块和向量化

### 4. 开始提问

在主界面的输入框中输入问题，例如：

**测试问题 1** (基础概念):
```
什么是 Python 的列表推导式？
```

**测试问题 2** (代码示例):
```
如何在 Python 中读取文件？
```

**测试问题 3** (综合查询):
```
Python 有哪些数据类型？
```

**测试问题 4** (不相关问题):
```
今天天气怎么样？
```

### 5. 查看答案

系统会返回：
- 📝 **答案**: 基于文档内容的回答
- 📖 **来源引用**: 答案来自哪个文档的哪个章节
- 📊 **相似度分数**: 文档与问题的相关程度

### 6. 管理文档

在侧边栏可以：
- 查看已上传的文档列表
- 删除不需要的文档
- 查看数据库统计信息

## ⚙️ 配置说明

### 当前配置文件 (.env)

```env
# LLM Backend Configuration
LLM_BACKEND=openai

# OpenAI-compatible API (MCP CatPaw)
OPENAI_BASE_URL=http://localhost:8080/v1
OPENAI_API_KEY=catpaw
OPENAI_MODEL=gpt-3.5-turbo

# 其他配置...
```

### 切换到其他后端

如果想使用其他 LLM 后端，编辑 `.env` 文件：

**使用 Ollama**:
```env
LLM_BACKEND=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
```

**使用 Claude API**:
```env
LLM_BACKEND=claude
ANTHROPIC_API_KEY=your_api_key_here
```

修改后重启应用：
```bash
# 停止当前应用 (Ctrl+C)
# 重新启动
cd ~/knowledge-base-rag
python3 -m streamlit run app.py
```

## 🔍 验证系统运行

### 检查清单

- [ ] 浏览器能访问 http://localhost:8501
- [ ] 侧边栏显示 "✓ OpenAI API (gpt-3.5-turbo) 已连接"
- [ ] 能够上传文档
- [ ] 上传后显示处理进度
- [ ] 能够输入问题并提交
- [ ] 能够看到答案和来源引用
- [ ] 不相关问题会被正确识别

### 测试命令

在终端检查 MCP 服务：
```bash
curl http://localhost:8080/v1/models
```

应该返回可用的模型列表。

## 🐛 故障排除

### Q: 侧边栏显示 "✗ 未连接"

**A**: 检查 MCP 服务
```bash
# 测试 MCP 连接
curl http://localhost:8080/v1/models

# 如果失败，检查 MCP 是否运行
# 查看 MCP 配置和日志
```

### Q: 上传文档失败

**A**: 检查：
1. 文件格式是否为 TXT 或 Markdown
2. 文件大小是否合理（建议 < 10MB）
3. 文件编码是否正确

### Q: 问答没有返回结果

**A**:
1. 确保已上传相关文档
2. 检查问题是否与文档内容相关
3. 查看终端日志了解详细错误

### Q: 应用无法访问

**A**:
```bash
# 检查应用是否运行
ps aux | grep streamlit

# 重启应用
cd ~/knowledge-base-rag
python3 -m streamlit run app.py
```

## 📊 性能优化

### 调整检索参数

编辑 `.env` 文件：

```env
# 检索的文档数量 (默认 5)
TOP_K=5

# 相似度阈值 (默认 0.5，范围 0-1)
SIMILARITY_THRESHOLD=0.5

# 文本块大小 (默认 800)
CHUNK_SIZE=800

# 块重叠大小 (默认 200)
CHUNK_OVERLAP=200
```

### 使用不同的模型

如果 MCP 支持多个模型，可以在 `.env` 中修改：

```env
OPENAI_MODEL=gpt-4  # 或其他可用模型
```

## 🎉 功能特点

✅ **完全免费** - 使用 MCP 本地服务，无需外部 API Key
✅ **数据隐私** - 所有数据本地处理
✅ **实时问答** - 快速响应用户问题
✅ **来源追溯** - 每个答案都标注来源
✅ **智能检测** - 自动识别不相关问题

## 📚 下一步

1. **上传更多文档** - 构建你的知识库
2. **调整参数** - 优化检索和回答质量
3. **运行测试** - 验证系统功能
   ```bash
   cd ~/knowledge-base-rag
   python3 tests/test_cases.py
   ```

## 🛑 停止应用

在运行 Streamlit 的终端按 `Ctrl+C`

或：
```bash
# 查找进程
ps aux | grep streamlit

# 终止进程
kill <PID>
```

## 📞 需要帮助？

- 查看主 README: `~/knowledge-base-rag/README.md`
- 查看架构文档: `~/knowledge-base-rag/docs/architecture.md`
- 检查日志输出了解详细错误信息

---

**祝使用愉快！🚀**

如有问题随时询问！
