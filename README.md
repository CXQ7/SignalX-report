# 舆情分析系统异步API (SignalX-report)

一个基于FastAPI的舆情分析系统，提供异步处理的图表生成和文本内容生成功能。

## 概述

SignalX-report 是一个专门用于生成舆情分析报表的微服务。它提供了一系列 RESTful API，用于生成各种图表（如走势图、词云图）和文本分析（如新闻摘要、报告生成）。所有耗时任务均采用异步处理模式，确保高并发下的系统稳定性。

### 核心功能

- **图片生成**: 舆情走势图、信息来源分布饼图、词云图、综合分析图表
- **文本生成**: 新闻内容概括、媒体新闻分析、综合分析、报告摘要
- **任务管理**: 异步任务提交、状态查询、批量查询、结果缓存
- **综合报表**: 自动整合多维度分析结果

## 快速开始

### 1. 环境准备

确保已安装 Python 3.9+，并安装项目依赖：

```bash
pip install -r requirements.txt
```

配置 `.env` 文件（参考 `.env.example`）：

```bash
PGDATABASE_URL=postgresql://user:password@localhost:5432/sentiment_db
# ...其他配置
```

### 2. 启动服务

**本地开发运行**:

```bash
bash scripts/http_run.sh -p 5000
```

或直接使用 uvicorn:

```bash
# Windows
set PYTHONPATH=%PYTHONPATH%;%cd%;%cd%\src
uvicorn src.api.sentiment.app:app --host 0.0.0.0 --port 5000 --reload

# Linux/Mac
export PYTHONPATH=$PYTHONPATH:$(pwd):$(pwd)/src
uvicorn src.api.sentiment.app:app --host 0.0.0.0 --port 5000 --reload
```

### 3. 验证服务

- **健康检查**: `curl http://localhost:5000/health`
- **API文档**: 访问 `http://localhost:5000/docs`

## 使用示例

### 创建任务 (如：舆情走势图)

```bash
curl -X POST "http://localhost:5000/trend-chart" \
  -H "Content-Type: application/json" \
  -d '{
    "keyword": "产品A",
    "start_time": "2025-08-01T00:00:00",
    "end_time": "2025-08-31T23:59:59",
    "event_list": []
  }'
```

### 查询任务状态

```bash
curl http://localhost:5000/task/{task_id}
```

_注意：具体的API路径可能没有 `/api/sentiment` 前缀，请以实际部署为准或查看 `docs`_

## 项目结构

- `src/api/sentiment`: 核心API逻辑
- `src/storage`: 数据库与存储逻辑
- `docs/`: 详细文档
  - [API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md): 完整接口文档
  - [DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md): 部署指南
  - [ARCHITECTURE.md](docs/ARCHITECTURE.md): 系统架构说明
- `scripts/`: 启动与工具脚本

## 常见问题与部署修复

如果遇到 `ModuleNotFoundError: No module named 'src'` 错误，请确保启动时设置了 `PYTHONPATH`。
参考 `scripts/http_run.sh` 中的设置：

```bash
export PYTHONPATH="${WORK_DIR}:${WORK_DIR}/src:${PYTHONPATH}"
```

推荐在生产环境中使用 `src.api.sentiment.app:app` 作为入口，而不是 `main.py`。
