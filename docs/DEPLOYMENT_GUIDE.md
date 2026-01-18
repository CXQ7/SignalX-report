# 舆情分析系统部署指南

## 环境要求

- Python 3.9+
- PostgreSQL 12+
- Redis 6+ (可选，用于任务队列)
- 对象存储服务 (S3兼容)

## 安装步骤

### 1. 克隆项目

```bash
git clone <repository-url>
cd sentiment-analysis-api
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

需要确保已安装以下依赖：

- FastAPI
- SQLAlchemy
- psycopg2
- matplotlib
- wordcloud
- jieba
- Pillow

### 3. 配置环境变量

创建 `.env` 文件：

```bash
# 数据库配置
PGDATABASE_URL=postgresql://user:password@localhost:5432/sentiment_db

# 对象存储配置
S3_ENDPOINT_URL=https://your-s3-endpoint.com
S3_ACCESS_KEY=your-access-key
S3_SECRET_KEY=your-secret-key
S3_BUCKET_NAME=sentiment-bucket

# 大模型配置
LLM_API_KEY=your-llm-api-key
LLM_BASE_URL=https://your-llm-endpoint.com

# 日志配置
LOG_LEVEL=INFO
```

### 4. 初始化数据库

创建数据库表：

```python
from src.storage.database.db import get_engine, get_sessionmaker
from src.storage.database.shared.sentiment_model import Base

engine = get_engine()
Base.metadata.create_all(bind=engine)

print("数据库表创建成功!")
```

或者使用 Alembic 迁移工具：

```bash
# 初始化Alembic
alembic init alembic

# 生成迁移脚本
alembic revision --autogenerate -m "Initial migration"

# 执行迁移
alembic upgrade head
```

### 5. 配置中文字体

为了正确显示中文，需要配置Matplotlib的中文字体：

下载中文字体文件（如 SimHei.ttf），放置到系统字体目录，并在代码中配置：

```python
import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
```

## 运行服务

### 开发模式

```bash
python -m src.api.sentiment.app
```

或使用 uvicorn：

```bash
uvicorn src.api.sentiment.app:app --host 0.0.0.0 --port 8000 --reload
```

### 生产模式

使用 Gunicorn + Uvicorn：

```bash
pip install gunicorn

gunicorn src.api.sentiment.app:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --access-logfile - \
  --error-logfile -
```

### 使用 Docker

创建 `Dockerfile`:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "src.api.sentiment.app:app", "--host", "0.0.0.0", "--port", "8000"]
```

构建并运行：

```bash
docker build -t sentiment-api .
docker run -d -p 8000:8000 --env-file .env sentiment-api
```

### 使用 Docker Compose

创建 `docker-compose.yml`:

```yaml
version: "3.8"

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - PGDATABASE_URL=postgresql://postgres:password@db:5432/sentiment_db
    depends_on:
      - db
      - redis

  db:
    image: postgres:13
    environment:
      - POSTGRES_DB=sentiment_db
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:6-alpine
    ports:
      - "6379:6379"

volumes:
  postgres_data:
```

启动服务：

```bash
docker-compose up -d
```

## 验证部署

### 1. 健康检查

```bash
curl http://localhost:8000/health
```

预期响应：

```json
{
  "status": "healthy",
  "service": "sentiment-analysis-api"
}
```

### 2. 访问API文档

浏览器访问：`http://localhost:8000/docs`

### 3. 测试API

```bash
# 创建测试任务
curl -X POST "http://localhost:8000/api/sentiment/news-summary" \
  -H "Content-Type: application/json" \
  -d '{
    "keyword": "测试关键词",
    "start_time": "2025-08-01T00:00:00",
    "end_time": "2025-08-31T23:59:59",
    "news_content": "这是一条测试新闻内容"
  }'

# 查询任务状态
curl http://localhost:8000/api/sentiment/task/{task_id}
```

## 监控和日志

### 日志配置

日志级别可通过环境变量 `LOG_LEVEL` 设置：

- DEBUG
- INFO
- WARNING
- ERROR
- CRITICAL

### 日志文件

在生产环境中，建议将日志输出到文件：

```bash
gunicorn src.api.sentiment.app:app \
  --access-logfile logs/access.log \
  --error-logfile logs/error.log
```

### 性能监控

可以使用以下工具进行监控：

- **Prometheus + Grafana**: 监控系统指标和API性能
- **APM工具**: 如 Sentry、Datadog 等
- **数据库监控**: 监控PostgreSQL性能

## 扩展和优化

### 1. 使用任务队列

当前实现使用 asyncio 处理异步任务，对于生产环境，建议使用专业的任务队列：

- **Celery + Redis/RabbitMQ**: 更强大的任务调度能力
- **RQ (Redis Queue)**: 轻量级任务队列

### 2. 增加缓存层

使用 Redis 缓存常见查询结果：

```python
import redis

redis_client = redis.Redis(host='localhost', port=6379, db=0)

# 缓存任务结果
redis_client.setex(f"task:{task_id}", 86400, json.dumps(result))

# 读取缓存
cached = redis_client.get(f"task:{task_id}")
```

### 3. 负载均衡

使用 Nginx 作为反向代理和负载均衡：

```nginx
upstream sentiment_api {
    server 127.0.0.1:8000;
    server 127.0.0.1:8001;
    server 127.0.0.1:8002;
}

server {
    listen 80;
    server_name api.example.com;

    location / {
        proxy_pass http://sentiment_api;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 4. 数据库优化

- 添加适当的索引
- 使用连接池
- 定期清理旧数据

```sql
-- 添加索引
CREATE INDEX idx_task_create_time ON task(create_time);
CREATE INDEX idx_task_status ON task(status);
CREATE INDEX idx_record_keyword_time ON record(keyword, publish_time);

-- 清理30天前的旧任务
DELETE FROM task WHERE create_time < NOW() - INTERVAL '30 days';
```

## 安全配置

### 1. API认证

添加API Key或JWT认证：

```python
from fastapi import Security, HTTPException
from fastapi.security import APIKeyHeader

api_key_header = APIKeyHeader(name="X-API-Key")

async def verify_api_key(api_key: str = Security(api_key_header)):
    if api_key != os.getenv("API_KEY"):
        raise HTTPException(status_code=403, detail="Invalid API Key")
    return api_key
```

### 2. 速率限制

使用 slowapi 或类似工具实现速率限制：

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.get("/api/sentiment/trend-chart")
@limiter.limit("10/minute")
async def create_trend_chart():
    ...
```

### 3. HTTPS配置

在生产环境中使用HTTPS：

```bash
# 使用Let's Encrypt获取免费证书
certbot --nginx -d api.example.com
```

## 故障排查

### 常见问题

1. **数据库连接失败**
   - 检查数据库URL配置
   - 确认数据库服务运行正常
   - 检查防火墙设置

2. **中文字体显示乱码**
   - 下载并安装中文字体
   - 配置Matplotlib字体路径

3. **任务执行超时**
   - 增加任务超时时间
   - 优化处理逻辑
   - 检查资源使用情况

4. **内存占用过高**
   - 限制并发任务数
   - 及时释放资源
   - 使用对象池

### 日志分析

查看错误日志：

```bash
tail -f logs/error.log
```

分析慢查询：

```sql
-- 查看慢查询
SELECT query, mean_exec_time, calls
FROM pg_stat_statements
ORDER BY mean_exec_time DESC
LIMIT 10;
```

## 备份和恢复

### 数据库备份

```bash
# 备份数据库
pg_dump -U postgres sentiment_db > backup.sql

# 恢复数据库
psql -U postgres sentiment_db < backup.sql
```

### 对象存储备份

配置对象存储的跨区域复制或定期备份。

## 升级指南

### 升级代码

```bash
git pull origin main
pip install -r requirements.txt
```

### 数据库迁移

```bash
# 生成迁移脚本
alembic revision --autogenerate -m "Update schema"

# 执行迁移
alembic upgrade head
```

### 重启服务

```bash
# 如果使用systemd
sudo systemctl restart sentiment-api

# 如果使用Docker
docker-compose restart api
```

## 故障排查

### ModuleNotFoundError: No module named 'src'

如果启动时遇到此错误，通常是因为 Python 无法找到项目根目录下的 `src` 包。请尝试在启动命令前设置 `PYTHONPATH`：

```bash
# Linux / macOS
export PYTHONPATH=$PYTHONPATH:$(pwd)

# Windows
set PYTHONPATH=%PYTHONPATH%;%cd%
```

或者使用 `python -m` 方式启动模块：

```bash
python -m src.api.sentiment.app
```

## 联系支持

如有问题，请联系技术支持团队。

---

**最后更新**: 2025-08-03
