# 部署修复说明

## 问题诊断

### 错误信息
```
ModuleNotFoundError: No module named 'src'
```

### 问题原因
1. 启动脚本运行 `python src/main.py`
2. `main.py` 中使用 `from src.api.sentiment.routes import router`
3. Python无法找到 `src` 模块，因为当前目录不是Python包

## 解决方案

### 1. 修改启动脚本 `scripts/http_run.sh`

**修改前**：
```bash
python ${WORK_DIR}/src/main.py -m http -p $PORT
```

**修改后**：
```bash
# 添加 PYTHONPATH
export PYTHONPATH="${WORK_DIR}:${WORK_DIR}/src:${PYTHONPATH}"

# 使用 uvicorn 启动 FastAPI 应用
python -m uvicorn src.api.sentiment.app:app --host 0.0.0.0 --port ${PORT}
```

### 2. 关键改动说明

#### 为什么使用 uvicorn？
- `src/main.py` 是 LangGraph HTTP 服务器，不适合本项目
- `src/api/sentiment/app.py` 是 FastAPI 应用，更适合本项目
- uvicorn 是 FastAPI 推荐的生产级 ASGI 服务器

#### 为什么设置 PYTHONPATH？
- 确保Python能找到 `src` 模块
- 支持绝对导入：`from src.api.sentiment.routes import router`
- 避免相对导入带来的复杂性问题

## 验证测试

### 本地测试
```bash
# 启动服务
bash scripts/http_run.sh -p 5000

# 测试健康检查
curl http://localhost:5000/health

# 测试API
curl -X POST "http://localhost:5000/api/sentiment/trend-chart" \
  -H "Content-Type: application/json" \
  -d '{
    "keyword": "测试",
    "start_time": "2025-01-01T00:00:00",
    "end_time": "2025-01-31T23:59:59",
    "event_list": []
  }'
```

### 预期结果
```json
{
  "status": "healthy",
  "service": "sentiment-analysis-api"
}
```

```json
{
  "task_id": "...",
  "task_type": "trend_chart",
  "status": "pending",
  "message": "舆情走势图生成任务已创建"
}
```

## 项目结构

```
sentiment-analysis-api/
├── scripts/
│   └── http_run.sh          # ✅ 已修复
├── src/
│   ├── api/
│   │   └── sentiment/
│   │       ├── app.py       # FastAPI应用入口
│   │       └── routes.py    # API路由
│   └── main.py              # LangGraph服务器（未使用）
├── requirements.txt
└── .env
```

## 部署检查清单

- [x] 修复模块导入路径问题
- [x] 更新启动脚本使用 uvicorn
- [x] 添加 PYTHONPATH 环境变量
- [x] 本地测试通过
- [ ] 部署环境测试
- [ ] 生产环境验证

## 注意事项

1. **端口配置**：默认端口从 8000 改为 5000（可通过 `-p` 参数指定）
2. **日志目录**：FaaS 系统会自动处理日志目录，无需手动创建
3. **环境变量**：确保 `.env` 文件配置正确
4. **依赖安装**：确保所有依赖已安装

## 其他启动方式

### 方式1：直接使用 uvicorn
```bash
export PYTHONPATH="${PYTHONPATH}:$(pwd):$(pwd)/src"
uvicorn src.api.sentiment.app:app --host 0.0.0.0 --port 5000
```

### 方式2：使用 Python 模块
```bash
export PYTHONPATH="${PYTHONPATH}:$(pwd):$(pwd)/src"
python -m src.api.sentiment.app
```

### 方式3：使用启动脚本（推荐）
```bash
bash scripts/http_run.sh -p 5000
```
