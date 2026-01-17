# 舆情分析系统异步API

一个基于FastAPI的舆情分析系统，提供异步处理的图表生成和文本内容生成功能。

## 功能特性

### 核心功能

- **图片生成API**
  - 舆情走势图
  - 信息来源分布饼图
  - 词云图
  - 综合分析图表

- **文本生成API**
  - 新闻内容概括（≤100字）
  - 媒体新闻分析（≤200字）
  - 单关键词新闻概括整合
  - 单关键词新闻分析整合
  - 综合分析
  - 报告摘要

- **综合报表**
  - 支持多关键词的综合报表生成
  - 自动整合所有图表和分析内容

- **任务查询**
  - 单个任务查询
  - 批量任务查询（总查询接口）

### 技术特性

- ✅ 异步处理：所有生成任务均为异步执行
- ✅ 结果缓存：24小时内相同参数可复用结果
- ✅ 任务重试：失败任务自动重试（最多3次）
- ✅ 进度跟踪：实时查询任务状态和进度
- ✅ 数据复用：相同时间范围数据可多用户复用
- ✅ RESTful API：标准REST接口设计
- ✅ 自动文档：Swagger UI自动生成API文档

## 技术栈

- **Web框架**: FastAPI
- **数据库**: PostgreSQL + SQLAlchemy
- **异步处理**: asyncio
- **数据可视化**: Matplotlib + WordCloud
- **中文分词**: jieba
- **对象存储**: S3兼容
- **大模型**: 豆包/方舟大模型

## 项目结构

```
sentiment-analysis-api/
├── src/
│   ├── api/
│   │   └── sentiment/           # API模块
│   │       ├── __init__.py
│   │       ├── app.py           # FastAPI应用
│   │       ├── routes.py        # API路由
│   │       ├── task_manager.py  # 任务管理器
│   │       ├── task_handlers.py # 任务处理器
│   │       └── query_service.py # 查询服务
│   └── storage/
│       └── database/
│           └── shared/
│               ├── __init__.py
│               ├── model.py     # 基础模型
│               ├── sentiment_model.py   # 舆情系统数据库模型
│               └── sentiment_schema.py  # API Schema
├── docs/
│   ├── API_DOCUMENTATION.md     # API文档
│   └── DEPLOYMENT_GUIDE.md      # 部署指南
├── requirements.txt             # 依赖包
└── README_SENTIMENT_API.md      # 本文件
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件：

```bash
PGDATABASE_URL=postgresql://user:password@localhost:5432/sentiment_db
S3_ENDPOINT_URL=https://your-s3-endpoint.com
S3_ACCESS_KEY=your-access-key
S3_SECRET_KEY=your-secret-key
S3_BUCKET_NAME=sentiment-bucket
LLM_API_KEY=your-llm-api-key
LLM_BASE_URL=https://your-llm-endpoint.com
```

### 3. 初始化数据库

```python
from src.storage.database.db import get_engine
from src.storage.database.shared.sentiment_model import Base

engine = get_engine()
Base.metadata.create_all(bind=engine)
print("数据库初始化成功!")
```

### 4. 启动服务

```bash
python -m src.api.sentiment.app
```

或使用uvicorn：

```bash
uvicorn src.api.sentiment.app:app --host 0.0.0.0 --port 8000 --reload
```

### 5. 访问API文档

浏览器打开：`http://localhost:8000/docs`

## API使用示例

### 创建舆情走势图任务

```bash
curl -X POST "http://localhost:8000/api/sentiment/trend-chart" \
  -H "Content-Type: application/json" \
  -d '{
    "keyword": "产品A",
    "start_time": "2025-08-01T00:00:00",
    "end_time": "2025-08-31T23:59:59",
    "event_list": [
      {"event": "事件A", "time": "2025-08-03 04:44:44"},
      {"event": "事件B", "time": "2025-08-05 05:55:55"}
    ]
  }'
```

响应：
```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "task_type": "trend_chart",
  "status": "pending",
  "message": "舆情走势图生成任务已创建"
}
```

### 查询任务状态

```bash
curl http://localhost:8000/api/sentiment/task/550e8400-e29b-41d4-a716-446655440000
```

响应：
```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "task_type": "trend_chart",
  "status": "success",
  "params": {...},
  "result": {
    "success": true,
    "image_oss_url": "https://oss.example.com/trend_chart.png",
    "chart_type": "trend_chart"
  },
  "error_message": null,
  "retry_count": 0,
  "create_time": "2025-08-03T10:00:00",
  "update_time": "2025-08-03T10:05:00",
  "finish_time": "2025-08-03T10:05:00"
}
```

### 批量查询任务（总查询接口）

```bash
curl -X POST "http://localhost:8000/api/sentiment/tasks/query" \
  -H "Content-Type: application/json" \
  -d '{
    "task_ids": [
      "550e8400-e29b-41d4-a716-446655440000",
      "660e8400-e29b-41d4-a716-446655440001"
    ]
  }'
```

响应：
```json
{
  "total": 2,
  "success": 1,
  "failed": 0,
  "processing": 1,
  "pending": 0,
  "tasks": [
    {
      "task_id": "550e8400-e29b-41d4-a716-446655440000",
      "task_type": "trend_chart",
      "status": "success",
      "result": {
        "success": true,
        "image_oss_url": "https://oss.example.com/trend_chart.png"
      },
      "error_message": null
    },
    {
      "task_id": "660e8400-e29b-41d4-a716-446655440001",
      "task_type": "news-summary",
      "status": "processing",
      "result": null,
      "error_message": null
    }
  ]
}
```

## Python客户端示例

```python
import requests
import time

class SentimentAnalysisClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
    
    def create_trend_chart(self, keyword, start_time, end_time, event_list):
        """创建舆情走势图任务"""
        response = requests.post(
            f"{self.base_url}/api/sentiment/trend-chart",
            json={
                "keyword": keyword,
                "start_time": start_time,
                "end_time": end_time,
                "event_list": event_list
            }
        )
        return response.json()["task_id"]
    
    def create_news_summary(self, keyword, start_time, end_time, news_content):
        """创建新闻概括任务"""
        response = requests.post(
            f"{self.base_url}/api/sentiment/news-summary",
            json={
                "keyword": keyword,
                "start_time": start_time,
                "end_time": end_time,
                "news_content": news_content
            }
        )
        return response.json()["task_id"]
    
    def wait_for_task(self, task_id, timeout=300, interval=2):
        """等待任务完成"""
        start_time = time.time()
        while time.time() - start_time < timeout:
            response = requests.get(f"{self.base_url}/api/sentiment/task/{task_id}")
            result = response.json()
            status = result["status"]
            
            if status == "success":
                return result["result"]
            elif status == "failed":
                raise Exception(f"任务失败: {result['error_message']}")
            
            time.sleep(interval)
        
        raise TimeoutError(f"任务超时: {task_id}")
    
    def batch_query(self, task_ids):
        """批量查询任务"""
        response = requests.post(
            f"{self.base_url}/api/sentiment/tasks/query",
            json={"task_ids": task_ids}
        )
        return response.json()


# 使用示例
client = SentimentAnalysisClient()

# 创建舆情走势图
task_id = client.create_trend_chart(
    keyword="产品A",
    start_time="2025-08-01T00:00:00",
    end_time="2025-08-31T23:59:59",
    event_list=[
        {"event": "事件A", "time": "2025-08-03 04:44:44"}
    ]
)

# 等待任务完成
result = client.wait_for_task(task_id)
print(f"图片URL: {result['image_oss_url']}")

# 创建多个任务
task_ids = []
for i in range(5):
    task_id = client.create_news_summary(
        keyword=f"产品{i}",
        start_time="2025-08-01T00:00:00",
        end_time="2025-08-31T23:59:59",
        news_content="新闻内容..."
    )
    task_ids.append(task_id)

# 批量查询任务
batch_result = client.batch_query(task_ids)
print(f"成功: {batch_result['success']}, 失败: {batch_result['failed']}")
```

## 数据库设计

### 核心表

1. **task** - 异步任务表
   - task_id: 任务唯一标识
   - task_type: 任务类型
   - status: 任务状态
   - params: 任务参数
   - result: 任务结果
   - retry_count: 重试次数

2. **event_report** - 事件报表表
   - keyword: 关键词
   - heat: 热度值
   - event_time: 事件时间

3. **keyword_report** - 关键词报表表
   - keyword_id: 关键词ID
   - trend_data: 舆情走势图数据
   - source_distribution: 信息来源分布数据
   - word_cloud_data: 词云图数据
   - news_summary: 新闻内容概括
   - media_analysis: 媒体新闻分析

4. **report** - 用户报表表
   - user_id: 用户ID
   - config_id: 配置ID
   - image_oss_path: 图片集合OSS路径
   - report_text: 报告文字内容
   - push_status: 推送状态

5. **record** - 舆情记录表
   - keyword: 关键词
   - title: 标题
   - content: 内容
   - source: 来源渠道
   - publish_time: 发布时间
   - url: 原文链接
   - heat: 热度值

## 文档

- **API文档**: [docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md)
- **部署指南**: [docs/DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md)
- **在线文档**: 启动服务后访问 `http://localhost:8000/docs`

## 生产部署

### 使用Docker

```bash
# 构建镜像
docker build -t sentiment-api .

# 运行容器
docker run -d -p 8000:8000 --env-file .env sentiment-api
```

### 使用Docker Compose

```bash
# 启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f api
```

### 使用Gunicorn

```bash
pip install gunicorn

gunicorn src.api.sentiment.app:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
```

详细部署说明请参考 [部署指南](docs/DEPLOYMENT_GUIDE.md)

## 性能优化建议

1. **使用任务队列**: 生产环境建议使用 Celery + Redis 替代 asyncio
2. **增加缓存层**: 使用 Redis 缓存常见查询结果
3. **负载均衡**: 使用 Nginx 进行负载均衡
4. **数据库优化**: 添加索引、使用连接池
5. **资源限制**: 控制并发任务数，避免资源耗尽

## 监控和日志

- 日志级别通过环境变量 `LOG_LEVEL` 配置
- 建议在生产环境使用 APM 工具（如 Sentry、Datadog）
- 定期检查数据库性能和慢查询

## 贡献指南

欢迎提交 Issue 和 Pull Request！

## 许可证

MIT License

## 联系方式

如有问题，请联系技术支持团队。

---

**最后更新**: 2025-08-03
