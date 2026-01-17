# 舆情分析系统API文档

## 概述

舆情分析系统API提供了一系列异步处理接口，用于生成舆情分析相关的图表和文本内容。系统采用任务队列机制，所有生成任务均为异步执行，并支持结果缓存和任务重试。

## 基础信息

- **Base URL**: `http://localhost:8000`
- **API文档**: `http://localhost:8000/docs`
- **版本**: v1.0.0

## 核心特性

1. **异步处理**: 所有生成任务均为异步执行，立即返回任务ID
2. **结果缓存**: 相同参数的任务可复用24小时内的结果
3. **任务重试**: 失败任务自动重试，最多3次
4. **进度跟踪**: 支持单个任务查询和批量任务查询
5. **数据复用**: 相同时间范围的数据可多用户复用

## API分类

### 1. 图片生成API

#### 1.1 生成舆情走势图

**接口**: `POST /api/sentiment/trend-chart`

**请求参数**:
```json
{
  "keyword": "产品A",
  "start_time": "2025-08-01T00:00:00",
  "end_time": "2025-08-31T23:59:59",
  "event_list": [
    {"event": "事件A", "time": "2025-08-03 04:44:44"},
    {"event": "事件B", "time": "2025-08-05 05:55:55"}
  ]
}
```

**响应**:
```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "task_type": "trend_chart",
  "status": "pending",
  "message": "舆情走势图生成任务已创建"
}
```

#### 1.2 生成信息来源分布饼图

**接口**: `POST /api/sentiment/source-pie`

**请求参数**:
```json
{
  "keyword": "产品A",
  "start_time": "2025-08-01T00:00:00",
  "end_time": "2025-08-31T23:59:59",
  "source_data": {
    "渠道A": 0.4,
    "渠道B": 0.3,
    "渠道C": 0.3
  }
}
```

#### 1.3 生成词云图

**接口**: `POST /api/sentiment/word-cloud`

**请求参数**:
```json
{
  "keyword": "产品A",
  "start_time": "2025-08-01T00:00:00",
  "end_time": "2025-08-31T23:59:59",
  "word_freq": {
    "质量": 0.6,
    "价格": 0.5,
    "服务": 0.4
  }
}
```

#### 1.4 生成综合图表

**接口**: `POST /api/sentiment/comprehensive-chart`

**请求参数**:
```json
{
  "keywords": ["产品A", "产品B"],
  "start_time": "2025-08-01T00:00:00",
  "end_time": "2025-08-31T23:59:59",
  "chart_data": {
    "data1": [...],
    "data2": [...]
  }
}
```

### 2. 文本生成API

#### 2.1 生成新闻内容概括

**接口**: `POST /api/sentiment/news-summary`

**请求参数**:
```json
{
  "keyword": "产品A",
  "start_time": "2025-08-01T00:00:00",
  "end_time": "2025-08-31T23:59:59",
  "news_content": "新闻内容..."
}
```

**说明**: 生成的概括严格控制在100字以内

#### 2.2 生成媒体新闻分析

**接口**: `POST /api/sentiment/media-analysis`

**请求参数**:
```json
{
  "keyword": "产品A",
  "start_time": "2025-08-01T00:00:00",
  "end_time": "2025-08-31T23:59:59",
  "news_content": "新闻内容..."
}
```

**说明**: 生成的分析严格控制在200字以内

#### 2.3 整合单关键词新闻概括

**接口**: `POST /api/sentiment/keyword-summary`

**请求参数**:
```json
{
  "keyword": "产品A",
  "start_time": "2025-08-01T00:00:00",
  "end_time": "2025-08-31T23:59:59",
  "summaries": ["概括1", "概括2", "概括3"]
}
```

#### 2.4 整合单关键词新闻分析

**接口**: `POST /api/sentiment/keyword-analysis`

**请求参数**:
```json
{
  "keyword": "产品A",
  "start_time": "2025-08-01T00:00:00",
  "end_time": "2025-08-31T23:59:59",
  "analyses": ["分析1", "分析2", "分析3"]
}
```

#### 2.5 生成综合分析

**接口**: `POST /api/sentiment/comprehensive-analysis`

**请求参数**:
```json
{
  "keywords": ["产品A", "产品B"],
  "start_time": "2025-08-01T00:00:00",
  "end_time": "2025-08-31T23:59:59",
  "keyword_analyses": {
    "产品A": "分析内容...",
    "产品B": "分析内容..."
  }
}
```

#### 2.6 生成报告摘要

**接口**: `POST /api/sentiment/report-summary`

**请求参数**:
```json
{
  "keywords": ["产品A", "产品B"],
  "start_time": "2025-08-01T00:00:00",
  "end_time": "2025-08-31T23:59:59",
  "summaries": {
    "产品A": "概括内容...",
    "产品B": "概括内容..."
  },
  "comprehensive_analysis": "综合分析内容..."
}
```

### 3. 综合报表API

#### 3.1 生成综合报表

**接口**: `POST /api/sentiment/report/generate`

**请求参数**:
```json
{
  "user_id": 1,
  "config_id": 1,
  "keywords": ["产品A", "产品B"],
  "start_time": "2025-08-01T00:00:00",
  "end_time": "2025-08-31T23:59:59"
}
```

**响应**:
```json
{
  "report_id": 1,
  "status": "processing",
  "message": "综合报表生成中"
}
```

#### 3.2 查询报表

**接口**: `GET /api/sentiment/report/{report_id}`

### 4. 任务查询API

#### 4.1 查询单个任务

**接口**: `GET /api/sentiment/task/{task_id}`

**响应**:
```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "task_type": "trend_chart",
  "status": "success",
  "params": {...},
  "result": {
    "success": true,
    "image_oss_url": "https://oss.example.com/image.png",
    "chart_type": "trend_chart"
  },
  "error_message": null,
  "retry_count": 0,
  "create_time": "2025-08-03T10:00:00",
  "update_time": "2025-08-03T10:05:00",
  "finish_time": "2025-08-03T10:05:00"
}
```

#### 4.2 批量查询任务（总查询接口）

**接口**: `POST /api/sentiment/tasks/query`

**请求参数**:
```json
{
  "task_ids": [
    "550e8400-e29b-41d4-a716-446655440000",
    "660e8400-e29b-41d4-a716-446655440001"
  ]
}
```

**响应**:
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
        "image_oss_url": "https://oss.example.com/image.png"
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

## 任务状态说明

任务有以下4种状态：

- **pending**: 待处理
- **processing**: 处理中
- **success**: 成功
- **failed**: 失败

## 使用流程

### 典型使用流程

1. **调用生成API**: 调用任意生成API（如舆情走势图），获取task_id
2. **查询任务状态**: 使用task_id调用查询API，获取任务状态
3. **获取结果**: 当任务状态为success时，从result字段获取生成结果

### 示例代码

```python
import requests
import time

# 1. 创建舆情走势图生成任务
response = requests.post(
    "http://localhost:8000/api/sentiment/trend-chart",
    json={
        "keyword": "产品A",
        "start_time": "2025-08-01T00:00:00",
        "end_time": "2025-08-31T23:59:59",
        "event_list": [
            {"event": "事件A", "time": "2025-08-03 04:44:44"}
        ]
    }
)
task_id = response.json()["task_id"]
print(f"任务ID: {task_id}")

# 2. 轮询查询任务状态
while True:
    response = requests.get(f"http://localhost:8000/api/sentiment/task/{task_id}")
    result = response.json()
    status = result["status"]
    
    if status == "success":
        print("任务成功!")
        print(f"结果: {result['result']}")
        break
    elif status == "failed":
        print(f"任务失败: {result['error_message']}")
        break
    else:
        print(f"任务状态: {status}, 等待中...")
        time.sleep(2)
```

### 批量任务查询示例

```python
# 创建多个任务
task_ids = []
for i in range(5):
    response = requests.post(
        "http://localhost:8000/api/sentiment/news-summary",
        json={
            "keyword": f"产品{i}",
            "start_time": "2025-08-01T00:00:00",
            "end_time": "2025-08-31T23:59:59",
            "news_content": "新闻内容..."
        }
    )
    task_ids.append(response.json()["task_id"])

# 批量查询任务
response = requests.post(
    "http://localhost:8000/api/sentiment/tasks/query",
    json={"task_ids": task_ids}
)
result = response.json()

print(f"总任务数: {result['total']}")
print(f"成功: {result['success']}")
print(f"失败: {result['failed']}")
print(f"处理中: {result['processing']}")

for task in result["tasks"]:
    print(f"{task['task_id']}: {task['status']}")
```

## 错误处理

API返回标准HTTP状态码：

- **200**: 成功
- **400**: 请求参数错误
- **404**: 任务不存在
- **500**: 服务器内部错误

错误响应格式：
```json
{
  "detail": "错误信息"
}
```

## 性能优化

### 结果缓存

系统自动缓存24小时内相同参数的任务结果，避免重复计算。

### 数据复用

相同时间范围的数据可多用户复用，提高处理效率。

## 注意事项

1. **异步处理**: 所有生成任务都是异步的，不要在主线程中长时间等待
2. **任务ID保存**: 请妥善保存任务ID，用于后续查询
3. **重试机制**: 失败任务会自动重试3次，无需手动重试
4. **结果有效期**: 缓存结果保留24小时，超过时间需要重新生成
5. **并发限制**: 建议控制并发请求数，避免服务器过载

## 技术支持

如有问题，请联系技术支持团队或查看API文档：`http://localhost:8000/docs`
