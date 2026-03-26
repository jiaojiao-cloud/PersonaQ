# 手动操作步骤

由于自动安装脚本可能需要较长时间，这里提供手动操作的详细步骤。

## 当前状态

✅ 项目代码已完成
✅ 配置文件已更新
✅ 文档已完善
⏳ 需要安装 Ollama 和依赖包

## 手动完成步骤

### 步骤 1: 安装 Python 依赖

```bash
cd ~/knowledge-base-rag
pip3 install -r requirements.txt
```

**预计时间**: 5-10 分钟

**如果遇到问题**:
- 网络超时：使用国内镜像
  ```bash
  pip3 install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
  ```
- 权限问题：添加 `--user` 参数
  ```bash
  pip3 install --user -r requirements.txt
  ```

### 步骤 2: 安装 Ollama

#### 方法 A: 使用安装脚本（推荐）

在**新的终端窗口**中运行：
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

#### 方法 B: 手动下载

1. 访问：https://ollama.com/download
2. 下载 macOS 安装包（.dmg）
3. 双击安装

**预计时间**: 2-5 分钟

### 步骤 3: 启动 Ollama 服务

在**新的终端窗口**中运行：
```bash
ollama serve
```

**重要**: 保持这个终端窗口打开！

验证服务：
```bash
# 在另一个终端运行
curl http://localhost:11434/api/tags
```

应该返回 JSON 格式的响应。

### 步骤 4: 下载模型

在**新的终端窗口**中运行：
```bash
ollama pull llama3.2
```

**预计时间**: 5-15 分钟（取决于网络速度）
**模型大小**: 约 2GB

**可选的其他模型**:
```bash
# 中文更好的模型（4GB）
ollama pull qwen2.5:7b

# 更小的模型（1GB）
ollama pull llama3.2:1b
```

### 步骤 5: 验证配置

```bash
cd ~/knowledge-base-rag

# 检查 .env 文件
cat .env
```

应该看到：
```
USE_OLLAMA=True
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
...
```

### 步骤 6: 启动应用

```bash
cd ~/knowledge-base-rag
streamlit run app.py
```

或使用启动脚本：
```bash
./start.sh
```

应用将自动在浏览器中打开：http://localhost:8501

### 步骤 7: 测试应用

1. **检查连接状态**
   - 在侧边栏应该看到 "✓ Ollama 已连接 (llama3.2)"

2. **上传测试文档**
   - 点击侧边栏的"选择文件"
   - 选择以下文件：
     - `tests/sample_documents/python_basics.md`
     - `tests/sample_documents/machine_learning.txt`
   - 点击"上传文档"按钮
   - 等待处理完成

3. **测试问答**
   - 在主界面输入框输入："什么是 Python 的列表推导式？"
   - 点击"提交"
   - 查看答案和来源引用

## 快速检查清单

- [ ] Python 依赖已安装
- [ ] Ollama 已安装
- [ ] Ollama 服务正在运行
- [ ] llama3.2 模型已下载
- [ ] .env 文件配置正确
- [ ] Streamlit 应用已启动
- [ ] 浏览器已打开应用
- [ ] 侧边栏显示 Ollama 已连接
- [ ] 测试文档已上传
- [ ] 问答功能正常

## 常见问题

### Q: pip 安装很慢

**解决方案**:
```bash
# 使用清华镜像
pip3 install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 或使用阿里云镜像
pip3 install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/
```

### Q: Ollama 下载失败

**解决方案**:
1. 检查网络连接
2. 使用手动下载方式（访问 ollama.com）
3. 重试安装命令

### Q: 模型下载很慢

**解决方案**:
1. 耐心等待（可能需要 10-20 分钟）
2. 使用更小的模型：`ollama pull llama3.2:1b`
3. 检查网络速度

### Q: 端口 11434 被占用

**解决方案**:
```bash
# 查找占用进程
lsof -i :11434

# 终止进程
kill -9 <PID>

# 或使用不同端口
OLLAMA_HOST=0.0.0.0:11435 ollama serve
```

然后更新 `.env`:
```
OLLAMA_BASE_URL=http://localhost:11435
```

### Q: Streamlit 端口 8501 被占用

**解决方案**:
```bash
streamlit run app.py --server.port 8502
```

### Q: 看不到 "Ollama 已连接"

**解决方案**:
1. 确认 Ollama 服务正在运行：`curl http://localhost:11434/api/tags`
2. 确认模型已下载：`ollama list`
3. 检查 .env 配置
4. 重启 Streamlit 应用

## 完整的终端命令序列

**终端 1（Ollama 服务）**:
```bash
# 安装 Ollama（如果还没有）
curl -fsSL https://ollama.com/install.sh | sh

# 启动服务
ollama serve
# 保持运行，不要关闭此终端
```

**终端 2（下载模型）**:
```bash
# 下载模型
ollama pull llama3.2

# 验证
ollama list
```

**终端 3（运行应用）**:
```bash
cd ~/knowledge-base-rag

# 安装依赖（首次运行）
pip3 install -r requirements.txt

# 启动应用
streamlit run app.py
```

## 验证成功的标志

✅ **依赖安装成功**:
```bash
python3 -c "import streamlit; import chromadb; import sentence_transformers; print('All dependencies installed!')"
```

✅ **Ollama 服务运行**:
```bash
curl http://localhost:11434/api/tags
# 返回 JSON 响应
```

✅ **模型已下载**:
```bash
ollama list
# 看到 llama3.2
```

✅ **应用运行**:
- 浏览器自动打开 http://localhost:8501
- 侧边栏显示 "✓ Ollama 已连接"
- 可以上传文档和提问

## 下一步

完成所有步骤后：

1. 阅读 `QUICK_START.md` 了解使用技巧
2. 查看 `OLLAMA_SETUP.md` 了解高级配置
3. 运行测试：`python tests/test_cases.py`
4. 上传自己的文档开始使用！

## 获取帮助

如果遇到问题：
1. 检查上面的"常见问题"部分
2. 查看详细文档：`OLLAMA_SETUP.md`
3. 查看 Ollama 日志：`tail -f ~/.ollama/logs/server.log`
4. 查看 Streamlit 日志（在终端输出中）

祝使用顺利！🚀
