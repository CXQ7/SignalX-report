# 舆情分析系统架构设计

## 系统架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                         客户端应用                              │
│  (Web前端 / 移动端 / 第三方系统)                                 │
└─────────────────────────┬───────────────────────────────────────┘
                          │ HTTP/REST
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FastAPI 应用层                             │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │ 图片生成API   │  │ 文本生成API   │  │ 综合报表API   │         │
│  │ - 走势图      │  │ - 新闻概括    │  │ - 报表生成    │         │
│  │ - 饼图        │  │ - 媒体分析    │  │ - 报表查询    │         │
│  │ - 词云图      │  │ - 综合分析    │  │              │         │
│  │ - 综合图表    │  │ - 报告摘要    │  │              │         │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘         │
│         │                 │                 │                  │
│         └─────────────────┼─────────────────┘                  │
│                           ▼                                    │
│              ┌──────────────────────┐                          │
│              │   任务管理器          │                          │
│              │ (TaskManager)        │                          │
│              │ - 任务创建            │                          │
│              │ - 任务调度            │                          │
│              │ - 状态管理            │                          │
│              │ - 结果缓存            │                          │
│              └──────────┬───────────┘                          │
│                          ▼                                      │
│         ┌────────────────────────────────┐                     │
│         │        异步任务处理器           │                     │
│         └────────────────────────────────┘                     │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐                       │
│  │ 图表生成  │ │ 文本生成  │ │ 综合处理  │                       │
│  │ Handler  │ │ Handler  │ │ Handler  │                       │
│  └──────────┘ └──────────┘ └──────────┘                       │
└─────────────────────┬──────────────────────────────────────────┘
                      │
        ┌─────────────┼─────────────┐
        │             │             │
        ▼             ▼             ▼
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│ PostgreSQL  │ │ 对象存储(S3)│ │  大模型API   │
│  数据库     │ │             │ │  (豆包/方舟)│
└─────────────┘ └─────────────┘ └─────────────┘
```

## 数据流图

### 1. 图片生成流程

```
客户端请求
    │
    ▼
创建API端点
    │
    ▼
返回 task_id (异步)
    │
    ├─────────────────────────────────┐
    │                                 │
    ▼                                 ▼
任务管理器                       客户端查询
    │                                 │
    ├─ 检查缓存                        │
    │   ├─ 命中: 返回缓存结果          │
    │   └─ 未命中: 继续处理            │
    │                                 │
    ▼                                 ▼
创建任务记录                      查询任务状态
    │                                 │
    ├─ 状态: pending                  │
    │                                 │
    ▼                                 ▼
启动异步处理                      轮询查询
    │                                 │
    ├─ 状态: processing               │
    │                                 │
    ▼                                 ▼
执行处理器                        等待完成
    │                                 │
    ├─ Matplotlib生成图表             │
    ├─ 上传到对象存储                 │
    │                                 │
    ▼                                 ▼
更新任务状态                       获取结果
    │                                 │
    ├─ 状态: success                  │
    ├─ 保存OSS URL                    │
    │                                 │
    └─────────────────────────────────┘
```

### 2. 文本生成流程

```
客户端请求
    │
    ▼
创建API端点
    │
    ▼
返回 task_id (异步)
    │
    ▼
任务管理器
    │
    ├─ 检查缓存
    │   ├─ 命中: 返回缓存结果
    │   └─ 未命中: 继续处理
    │
    ▼
创建任务记录
    │
    ├─ 状态: pending
    │
    ▼
启动异步处理
    │
    ├─ 状态: processing
    │
    ▼
执行处理器
    │
    ├─ 构建Prompt
    ├─ 调用大模型API
    ├─ 处理返回结果
    │   └─ 字数限制检查
    │
    ▼
更新任务状态
    │
    ├─ 状态: success
    ├─ 保存生成文本
    │
    ▼
返回给客户端
```

### 3. 综合报表生成流程

```
客户端请求
    │
    ▼
创建综合报表任务
    │
    ▼
返回 report_id
    │
    ▼
报表生成协调器
    │
    ├─ 并行创建多个子任务
    │   ├─ 走势图任务
    │   ├─ 饼图任务
    │   ├─ 词云图任务
    │   ├─ 新闻概括任务
    │   ├─ 媒体分析任务
    │   └─ 综合分析任务
    │
    ├─ 等待所有任务完成
    │
    ├─ 整合结果
    │   ├─ 汇总图片URL
    │   ├─ 汇总文本内容
    │   └─ 生成报告摘要
    │
    ├─ 上传到对象存储
    │
    └─ 更新报表状态
        │
        ▼
    客户端查询报表
```

## 模块详细设计

### 1. 任务管理器 (TaskManager)

**职责**:
- 任务创建和生命周期管理
- 任务调度和执行
- 结果缓存管理
- 失败重试机制

**核心方法**:
```python
class TaskManager:
    async def create_task(task_type, params) -> task_id
    async def _execute_task(task_id)
    def _get_cached_task(task_type, params) -> Task
    async def query_task(task_id) -> Dict
    async def batch_query_tasks(task_ids) -> Dict
```

**状态流转**:
```
pending → processing → success
                 ↓
              failed
                 ↓ (retry < 3)
              pending
```

### 2. 任务处理器 (TaskHandlers)

**处理器类型**:

| 处理器 | 类型 | 输入 | 输出 | 集成依赖 |
|--------|------|------|------|----------|
| TrendChartHandler | 图片生成 | event_list | image_oss_url | Matplotlib |
| SourcePieHandler | 图片生成 | source_data | image_oss_url | Matplotlib |
| WordCloudHandler | 图片生成 | word_freq | image_oss_url | WordCloud |
| NewsSummaryHandler | 文本生成 | news_content | generated_text | 大模型API |
| MediaAnalysisHandler | 文本生成 | news_content | generated_text | 大模型API |
| KeywordSummaryHandler | 文本生成 | summaries | generated_text | 大模型API |
| KeywordAnalysisHandler | 文本生成 | analyses | generated_text | 大模型API |
| ComprehensiveChartHandler | 图片生成 | chart_data | image_oss_url | Matplotlib |
| ComprehensiveAnalysisHandler | 文本生成 | keyword_analyses | generated_text | 大模型API |
| ReportSummaryHandler | 文本生成 | summaries + analysis | generated_text | 大模型API |

### 3. 查询服务 (QueryService)

**功能**:
- 单个任务查询
- 批量任务查询
- 任务统计信息
- 失败任务列表
- 任务重试
- 旧数据清理

## 数据库设计

### 表关系图

```
┌─────────────┐
│   User      │
│  (用户表)   │
└──────┬──────┘
       │
       │ 1
       │
       │ n
       ▼
┌─────────────┐         ┌─────────────┐
│   Report    │────────→│   Task      │
│  (报表表)   │    n    │  (任务表)   │
└──────┬──────┘         └─────────────┘
       │
       │ n
       │
       ▼
┌─────────────┐
│   Keyword   │
│  (关键词表) │
└──────┬──────┘
       │
       │ n
       │
       ▼
┌─────────────┐         ┌─────────────┐
│KeywordReport│◄────────│ EventReport │
│(关键词报表) │    1    │  (事件表)   │
└─────────────┘         └─────────────┘
                                │
                                │ n
                                │
                                ▼
                        ┌─────────────┐
                        │   Record    │
                        │ (舆情记录)  │
                        └─────────────┘
```

### Task表设计

```sql
CREATE TABLE task (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    task_type VARCHAR(50) NOT NULL COMMENT '任务类型',
    task_id VARCHAR(64) UNIQUE NOT NULL COMMENT '任务UUID',
    status INT DEFAULT 0 COMMENT '0-pending,1-processing,2-success,3-failed',
    params JSON COMMENT '任务参数',
    result JSON COMMENT '任务结果',
    error_message TEXT COMMENT '错误信息',
    retry_count INT DEFAULT 0 COMMENT '重试次数',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    finish_time DATETIME COMMENT '完成时间',
    INDEX idx_task_id (task_id),
    INDEX idx_status (status),
    INDEX idx_create_time (create_time)
);
```

## API端点设计

### API分组

| 分组 | 前缀 | 说明 |
|------|------|------|
| 图片生成 | `/api/sentiment/trend-chart` | 走势图、饼图、词云图、综合图表 |
| 文本生成 | `/api/sentiment/news-summary` | 概括、分析、综合分析、摘要 |
| 综合报表 | `/api/sentiment/report` | 报表生成和查询 |
| 任务查询 | `/api/sentiment/task` | 单个任务查询、批量查询 |

### 总查询接口设计

**接口**: `POST /api/sentiment/tasks/query`

**请求**:
```json
{
  "task_ids": [
    "task-id-1",
    "task-id-2",
    "task-id-3"
  ]
}
```

**响应**:
```json
{
  "total": 3,
  "success": 2,
  "failed": 0,
  "processing": 1,
  "pending": 0,
  "tasks": [
    {
      "task_id": "task-id-1",
      "task_type": "trend_chart",
      "status": "success",
      "result": {
        "image_oss_url": "https://oss.example.com/image.png"
      },
      "error_message": null
    }
  ]
}
```

**优势**:
- 一次查询多个任务，减少请求次数
- 提供整体进度统计
- 适合综合报表等需要协调多个任务的场景

## 缓存策略

### 缓存层级

```
┌─────────────────────────────────┐
│  Level 1: 内存缓存              │
│  (相同请求会话内复用)           │
└─────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────┐
│  Level 2: 数据库缓存            │
│  (24小时内相同参数复用)         │
└─────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────┐
│  Level 3: 对象存储缓存          │
│  (生成的图片和文档持久化)       │
└─────────────────────────────────┘
```

### 缓存匹配规则

1. **精确匹配**: task_type + keyword + start_time + end_time
2. **模糊匹配**: task_type + keyword (时间范围在合理范围内)
3. **结果复用**: 对于图表和文本，直接返回缓存结果

## 错误处理策略

### 错误类型

| 错误类型 | HTTP状态码 | 处理策略 |
|----------|------------|----------|
| 参数错误 | 400 | 立即返回错误信息 |
| 任务不存在 | 404 | 返回404，建议检查task_id |
| 内部错误 | 500 | 记录日志，返回通用错误信息 |
| 超时 | 504 | 建议客户端重试 |

### 重试机制

```
任务失败
    │
    ├─ retry_count < 3
    │   │
    │   └─ 重置为 pending，重新执行
    │
    └─ retry_count >= 3
        │
        └─ 标记为 failed，不再重试
```

## 性能优化

### 1. 异步处理
- 使用 asyncio 实现异步任务
- 避免阻塞主线程
- 支持高并发请求

### 2. 结果缓存
- 相同参数任务复用结果
- 24小时缓存有效期
- 减少重复计算

### 3. 连接池
- 数据库连接池
- HTTP连接池
- 避免频繁创建连接

### 4. 批量操作
- 批量任务查询
- 批量数据库操作
- 减少IO次数

## 扩展性设计

### 1. 插件化处理器

```python
# 新增处理器只需注册
task_manager.register_handler("new_task_type", NewHandler.execute)
```

### 2. 水平扩展

- 多实例部署
- 负载均衡
- 共享数据库

### 3. 任务队列升级

```
当前: asyncio + 内存队列
升级: Celery + Redis/RabbitMQ
```

## 安全设计

### 1. API认证
- API Key认证
- JWT Token认证
- 请求签名验证

### 2. 速率限制
- 按用户/IP限制
- 按API类型限制
- 防止滥用

### 3. 数据加密
- 传输加密 (HTTPS)
- 敏感数据加密存储
- 密钥管理

## 监控和告警

### 监控指标

- 任务成功率
- 任务平均处理时长
- API响应时间
- 错误率
- 资源使用率

### 告警规则

- 任务失败率 > 10%
- 平均处理时长 > 60秒
- API响应时间 > 5秒
- 错误率 > 5%

---

**最后更新**: 2025-08-03
