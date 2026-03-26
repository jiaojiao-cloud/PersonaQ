# 🎯 最后几步 - 完成部署

## 当前状态

✅ **已完成**:
- 项目代码 100% 完成
- 配置文件已更新
- 文档已完善
- Ollama 已下载（100%）
- Python 依赖正在安装

⏳ **需要完成**:
- Ollama 需要手动安装（需要密码）
- 启动 Ollama 服务
- 下载模型
- 启动应用

---

## 📝 详细步骤（按顺序执行）

### 步骤 1: 手动安装 Ollama

Ollama 已经下载完成，但需要你的密码才能安装。

**方法 A - 使用下载的安装包**:

Ollama 可能已经下载到了临时目录。最简单的方法是直接下载安装包：

```bash
# 访问 Ollama 官网下载
open https://ollama.com/download
```

点击下载 macOS 版本，然后双击 `.dmg` 文件安装。

**方法 B - 重新运行安装脚本**（会提示输入密码）:

打开**新的终端窗口**，运行：
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

当提示输入密码时，输入你的 Mac 登录密码。

**验证安装**:
```bash
which ollama
ollama --version
```

应该看到 Ollama 的路径和版本号。

---

### 步骤 2: 启动 Ollama 服务

在**新的终端窗口**（保持打开）运行：

```bash
ollama serve
```

你应该看到类似输出：
```
Ollama is running on http://localhost:11434
```

**重要**:
- 保持这个终端窗口打开
- 不要关闭它
- 这是 Ollama 服务器

**验证服务**（在另一个终端）:
```bash
curl http://localhost:11434/api/tags
```

应该返回 JSON 格式的响应。

---

### 步骤 3: 下载模型

在**另一个新的终端窗口**运行：

```bash
ollama pull llama3.2
```

**预期**:
- 显示下载进度条
- 大小约 2GB
- 需要 5-15 分钟（取决于网络速度）

**其他可选模型**:
```bash
# 中文更好（4GB）
ollama pull qwen2.5:7b

# 更小更快（1GB）
ollama pull llama3.2:1b
```

**验证模型**:
```bash
ollama list
```

应该看到 `llama3.2` 在列表中。

---

### 步骤 4: 检查 Python 依赖

```bash
cd ~/knowledge-base-rag

# 检查是否已安装
python3 -c "import streamlit; import chromadb; import sentence_transformers; print('✓ 依赖已安装')"
```

**如果报错**，手动安装：
```bash
pip3 install -r requirements.txt

# 如果很慢，使用国内镜像
pip3 install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

---

### 步骤 5: 启动应用

```bash
cd ~/knowledge-base-rag
streamlit run app.py
```

**或使用启动脚本**:
```bash
./start.sh
```

**预期**:
- 终端显示启动信息
- 浏览器自动打开 http://localhost:8501
- 看到"个人知识库问答系统"界面

---

### 步骤 6: 验证连接

在应用的侧边栏，你应该看到：

```
🤖 LLM 状态
✓ Ollama 已连接 (llama3.2)
```

如果看到 "✗ Ollama 未连接"，检查：
1. Ollama 服务是否在运行（步骤 2）
2. 模型是否已下载（步骤 3）

---

### 步骤 7: 测试功能

#### 7.1 上传测试文档

1. 在侧边栏点击"选择文件"
2. 选择以下文件：
   ```
   ~/knowledge-base-rag/tests/sample_documents/python_basics.md
   ~/knowledge-base-rag/tests/sample_documents/machine_learning.txt
   ```
3. 点击"上传文档"按钮
4. 等待处理完成（显示进度条）

#### 7.2 测试问答

在主界面输入框输入以下问题并点击"提交"：

**测试 1 - 基础问题**:
```
什么是 Python 的列表推导式？
```

**预期**: 应该返回详细的解释，并引用 `python_basics.md` 文件。

**测试 2 - 代码示例**:
```
如何在 Python 中读取文件？
```

**预期**: 应该返回代码示例和说明。

**测试 3 - 不相关问题**:
```
今天天气怎么样？
```

**预期**: 应该明确告知文档中没有相关信息。

---

## 🎯 完整的终端布局

建议打开 **3 个终端窗口**：

**终端 1 - Ollama 服务** (保持运行):
```bash
ollama serve
```

**终端 2 - Streamlit 应用** (保持运行):
```bash
cd ~/knowledge-base-rag
streamlit run app.py
```

**终端 3 - 其他操作** (用于其他命令):
```bash
# 查看模型
ollama list

# 测试连接
curl http://localhost:11434/api/tags

# 等等...
```

---

## ✅ 成功标志

当你看到以下所有内容时，说明部署成功：

- [ ] `ollama --version` 显示版本号
- [ ] `ollama serve` 正在运行，显示 "running on http://localhost:11434"
- [ ] `ollama list` 显示 llama3.2 模型
- [ ] `curl http://localhost:11434/api/tags` 返回 JSON
- [ ] Streamlit 应用在浏览器中打开
- [ ] 侧边栏显示 "✓ Ollama 已连接"
- [ ] 可以上传文档
- [ ] 可以提问并获得答案
- [ ] 答案包含来源引用

---

## 🐛 常见问题

### Q: Ollama 安装需要密码

**A**: 正常现象。输入你的 Mac 登录密码即可。

### Q: 端口 11434 被占用

**A**:
```bash
# 查找占用进程
lsof -i :11434

# 终止进程
kill -9 <PID>
```

### Q: 模型下载很慢

**A**:
- 耐心等待（可能需要 10-20 分钟）
- 或使用更小的模型：`ollama pull llama3.2:1b`

### Q: pip 安装失败

**A**: 使用国内镜像：
```bash
pip3 install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### Q: Streamlit 端口 8501 被占用

**A**:
```bash
streamlit run app.py --server.port 8502
```

### Q: 看不到 "Ollama 已连接"

**A**:
1. 确认 `ollama serve` 正在运行
2. 确认模型已下载：`ollama list`
3. 重启 Streamlit 应用

---

## 📚 下一步

部署成功后：

1. **阅读使用指南**:
   - `QUICK_START.md` - 使用技巧
   - `OLLAMA_SETUP.md` - 高级配置

2. **运行测试**:
   ```bash
   python tests/test_cases.py
   ```

3. **上传自己的文档**:
   - 准备 TXT 或 Markdown 文件
   - 在应用中上传
   - 开始提问！

4. **尝试不同的模型**:
   ```bash
   ollama pull qwen2.5:7b
   ```
   然后修改 `.env` 中的 `OLLAMA_MODEL=qwen2.5:7b`

---

## 🎉 完成！

当你完成所有步骤后，你就拥有了一个：

✅ **完全免费** 的知识库问答系统
✅ **数据隐私** 保护（完全本地）
✅ **无限使用** （无 API 调用限制）
✅ **高质量** 的问答体验

---

## 📞 需要帮助？

如果遇到问题：

1. 查看 `MANUAL_STEPS.md` - 详细步骤
2. 查看 `OLLAMA_SETUP.md` - 故障排除
3. 查看 `STATUS.md` - 项目状态
4. 检查终端日志输出

---

**祝使用愉快！🚀**

有任何问题随时询问！
