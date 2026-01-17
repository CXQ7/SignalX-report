# 舆情分析系统 - 快速使用指南

## 🚀 当前环境快速启动

### 1. 查看服务状态

```bash
# 检查服务是否运行
curl http://localhost:8000/health

# 预期响应
# {"status":"healthy","service":"sentiment-analysis-api"}
```

### 2. 访问API文档

浏览器打开：`http://localhost:8000/docs`

这里有完整的交互式API文档，可以直接在线测试所有接口。

---

## 📝 API使用示例

### 示例1：生成舆情走势图

```bash
curl -X POST "http://localhost:8000/api/sentiment/trend-chart" \
  -H "Content-Type: application/json" \
  -d '{
    "keyword": "产品A",
    "start_time": "2025-01-01T00:00:00",
    "end_time": "2025-01-31T23:59:59",
    "event_list": [
      {"event": "新品发布", "time": "2025-01-10 10:00:00"},
      {"event": "促销活动", "time": "2025-01-20 14:30:00"}
    ]
  }'
```

**响应示例：**
```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "task_type": "trend_chart",
  "status": "pending",
  "message": "舆情走势图生成任务已创建"
}
```

### 示例2：查询任务状态

```bash
curl http://localhost:8000/api/sentiment/task/550e8400-e29b-41d4-a716-446655440000
```

**响应示例：**
```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "task_type": "trend_chart",
  "status": "success",
  "result": {
    "success": true,
    "image_oss_url": "https://oss.example.com/chart.png"
  },
  "error_message": null
}
```

### 示例3：生成词云图

```bash
curl -X POST "http://localhost:8000/api/sentiment/word-cloud" \
  -H "Content-Type: application/json" \
  -d '{
    "keyword": "产品A",
    "start_time": "2025-01-01T00:00:00",
    "end_time": "2025-01-31T23:59:59",
    "word_freq": {
      "质量": 100,
      "价格": 80,
      "服务": 70,
      "配送": 60,
      "售后": 50
    }
  }'
```

### 示例4：生成新闻内容概括

```bash
curl -X POST "http://localhost:8000/api/sentiment/news-summary" \
  -H "Content-Type: application/json" \
  -d '{
    "keyword": "产品A",
    "start_time": "2025-01-01T00:00:00",
    "end_time": "2025-01-31T23:59:59",
    "news_content": "产品A于本月发布，获得了用户的好评，质量优秀，价格合理，服务周到..."
  }'
```

### 示例5：批量查询任务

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

---

## 🎯 核心功能说明

### 图片生成API

| 接口 | 功能 | 输入参数 |
|------|------|----------|
| `/api/sentiment/trend-chart` | 舆情走势图 | keyword, start_time, end_time, event_list |
| `/api/sentiment/source-pie` | 信息来源分布饼图 | keyword, start_time, end_time, source_data |
| `/api/sentiment/word-cloud` | 词云图 | keyword, start_time, end_time, word_freq |
| `/api/sentiment/comprehensive-chart` | 综合图表 | keywords, start_time, end_time, chart_data |

### 文本生成API

| 接口 | 功能 | 输出长度 |
|------|------|----------|
| `/api/sentiment/news-summary` | 新闻内容概括 | ≤100字 |
| `/api/sentiment/media-analysis` | 媒体新闻分析 | ≤200字 |
| `/api/sentiment/keyword-summary` | 单关键词新闻概括整合 | 无限制 |
| `/api/sentiment/keyword-analysis` | 单关键词新闻分析整合 | 无限制 |
| `/api/sentiment/comprehensive-analysis` | 综合分析 | 无限制 |
| `/api/sentiment/report-summary` | 报告摘要 | 无限制 |

### 任务查询API

| 接口 | 功能 | 说明 |
|------|------|------|
| `GET /api/sentiment/task/{task_id}` | 查询单个任务 | 返回任务详细状态 |
| `POST /api/sentiment/tasks/query` | 批量查询任务 | 支持多个任务ID |
| `GET /api/sentiment/tasks/statistics` | 任务统计 | 返回统计信息 |

---

## 📊 任务状态说明

| 状态码 | 状态名称 | 说明 |
|--------|----------|------|
| 0 | pending | 待处理 |
| 1 | processing | 处理中 |
| 2 | success | 成功 |
| 3 | failed | 失败 |

---

## 🔧 高级功能

### 1. 结果缓存

系统会自动缓存24小时内的任务结果，相同参数的任务会直接返回缓存结果。

### 2. 任务重试

失败的任务会自动重试，最多重试3次。

### 3. 进度跟踪

通过任务查询接口可以实时跟踪任务处理进度。

---

## 🌐 Python客户端示例

```python
import requests
import time

BASE_URL = "http://localhost:8000"

def create_trend_chart(keyword, start_time, end_time, events):
    """创建舆情走势图任务"""
    url = f"{BASE_URL}/api/sentiment/trend-chart"
    data = {
        "keyword": keyword,
        "start_time": start_time,
        "end_time": end_time,
        "event_list": events
    }
    response = requests.post(url, json=data)
    return response.json()

def get_task_status(task_id):
    """查询任务状态"""
    url = f"{BASE_URL}/api/sentiment/task/{task_id}"
    response = requests.get(url)
    return response.json()

def wait_for_completion(task_id, max_wait=300, interval=5):
    """等待任务完成"""
    start_time = time.time()
    while time.time() - start_time < max_wait:
        result = get_task_status(task_id)
        if result['status'] in ['success', 'failed']:
            return result
        time.sleep(interval)
    return {'status': 'timeout'}

# 使用示例
if __name__ == "__main__":
    # 创建任务
    task = create_trend_chart(
        keyword="产品A",
        start_time="2025-01-01T00:00:00",
        end_time="2025-01-31T23:59:59",
        events=[
            {"event": "新品发布", "time": "2025-01-10 10:00:00"}
        ]
    )
    print(f"任务已创建: {task['task_id']}")

    # 等待完成
    result = wait_for_completion(task['task_id'])
    print(f"任务状态: {result['status']}")
    if result['status'] == 'success':
        print(f"图表URL: {result['result']['image_oss_url']}")
```

---

## 🐛 故障排查

### 问题1：服务无法启动

```bash
# 检查端口占用
netstat -tuln | grep 8000

# 检查日志
tail -f logs/app.log
```

### 问题2：数据库连接失败

```bash
# 检查环境变量
cat .env | grep PGDATABASE_URL

# 测试数据库连接
python -c "from coze_coding_dev_sdk.database import get_engine; print(get_engine())"
```

### 问题3：任务一直处于pending状态

```bash
# 检查任务处理器是否注册
curl http://localhost:8000/api/sentiment/tasks/statistics
```

---

## 📞 联系支持

如有问题，请查看：
- API文档：http://localhost:8000/docs
- 项目README：README_SENTIMENT_API.md
- API详细文档：docs/API_DOCUMENTATION.md
