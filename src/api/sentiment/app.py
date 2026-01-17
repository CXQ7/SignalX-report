"""
舆情分析系统API主应用
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from src.api.sentiment.routes import router as sentiment_router

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 创建FastAPI应用
app = FastAPI(
    title="舆情分析系统API",
    description="""
    舆情分析系统异步API，支持以下功能：
    
    ## 核心功能
    
    * **图片生成API**: 舆情走势图、信息来源分布饼图、词云图、综合图表
    * **文本生成API**: 新闻内容概括、媒体新闻分析、关键词概括整合、关键词分析整合、综合分析、报告摘要
    * **综合报表**: 支持多关键词的综合报表生成
    * **任务查询**: 支持单个任务查询和批量查询（总查询接口）
    
    ## 特性
    
    * 异步处理：所有生成任务均为异步执行
    * 结果缓存：相同参数的任务可复用结果
    * 任务重试：失败任务自动重试（最多3次）
    * 进度跟踪：实时查询任务状态和进度
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(sentiment_router)


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "舆情分析系统API",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "service": "sentiment-analysis-api"
    }


@app.on_event("startup")
async def startup_event():
    """应用启动事件"""
    logger.info("舆情分析系统API启动中...")
    logger.info("所有任务处理器已初始化")


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭事件"""
    logger.info("舆情分析系统API关闭中...")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
