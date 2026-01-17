"""
舆情分析系统API路由
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import List, Dict, Any
import logging

from src.storage.database.shared.sentiment_schema import (
    TaskResponse,
    TaskDetailResponse,
    BatchTaskQueryResponse,
    TrendChartRequest,
    SourcePieRequest,
    WordCloudRequest,
    NewsSummaryRequest,
    MediaAnalysisRequest,
    KeywordSummaryRequest,
    KeywordAnalysisRequest,
    ComprehensiveChartRequest,
    ComprehensiveAnalysisRequest,
    ReportSummaryRequest,
    ReportGenerateRequest,
    ReportGenerateResponse,
    ReportQueryResponse
)
from src.api.sentiment.task_manager import task_manager
from src.api.sentiment.task_handlers import (
    TrendChartHandler,
    SourcePieHandler,
    WordCloudHandler,
    NewsSummaryHandler,
    MediaAnalysisHandler,
    KeywordSummaryHandler,
    KeywordAnalysisHandler,
    ComprehensiveChartHandler,
    ComprehensiveAnalysisHandler,
    ReportSummaryHandler
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/sentiment", tags=["舆情分析"])


# ============ 图片生成API ============

@router.post("/trend-chart", response_model=TaskResponse, summary="生成舆情走势图")
async def create_trend_chart(request: TrendChartRequest):
    """
    生成舆情走势图
    
    - **keyword**: 关键词
    - **start_time**: 开始时间
    - **end_time**: 结束时间
    - **event_list**: 事件列表 [{"event": "事件A", "time": "2025-08-03 04:44:44"}]
    """
    try:
        task_id = await task_manager.create_task(
            task_type="trend_chart",
            params=request.model_dump(mode='json')  # 使用 json 模式序列化，自动转换 datetime
        )
        return TaskResponse(
            task_id=task_id,
            task_type="trend_chart",
            status="pending",
            message="舆情走势图生成任务已创建"
        )
    except Exception as e:
        logger.error(f"Error creating trend chart task: {str(e)}")
        raise HTTPException(status_code=500, detail=f"创建任务失败: {str(e)}")


@router.post("/source-pie", response_model=TaskResponse, summary="生成信息来源分布饼图")
async def create_source_pie(request: SourcePieRequest):
    """
    生成信息来源分布饼图
    
    - **keyword**: 关键词
    - **start_time**: 开始时间
    - **end_time**: 结束时间
    - **source_data**: 来源数据 {"渠道A": 0.4, "渠道B": 0.3}
    """
    try:
        task_id = await task_manager.create_task(
            task_type="source_pie",
            params=request.model_dump(mode='json')
        )
        return TaskResponse(
            task_id=task_id,
            task_type="source_pie",
            status="pending",
            message="信息来源分布饼图生成任务已创建"
        )
    except Exception as e:
        logger.error(f"Error creating source pie task: {str(e)}")
        raise HTTPException(status_code=500, detail=f"创建任务失败: {str(e)}")


@router.post("/word-cloud", response_model=TaskResponse, summary="生成词云图")
async def create_word_cloud(request: WordCloudRequest):
    """
    生成词云图
    
    - **keyword**: 关键词
    - **start_time**: 开始时间
    - **end_time**: 结束时间
    - **word_freq**: 词频数据 {"词A": 0.6, "词B": 0.5}
    """
    try:
        task_id = await task_manager.create_task(
            task_type="word_cloud",
            params=request.model_dump(mode='json')
        )
        return TaskResponse(
            task_id=task_id,
            task_type="word_cloud",
            status="pending",
            message="词云图生成任务已创建"
        )
    except Exception as e:
        logger.error(f"Error creating word cloud task: {str(e)}")
        raise HTTPException(status_code=500, detail=f"创建任务失败: {str(e)}")


@router.post("/comprehensive-chart", response_model=TaskResponse, summary="生成综合图表")
async def create_comprehensive_chart(request: ComprehensiveChartRequest):
    """
    生成综合分析图表（多关键词对比）
    
    - **keywords**: 关键词列表
    - **start_time**: 开始时间
    - **end_time**: 结束时间
    - **chart_data**: 图表数据
    """
    try:
        task_id = await task_manager.create_task(
            task_type="comprehensive_chart",
            params=request.model_dump(mode='json')
        )
        return TaskResponse(
            task_id=task_id,
            task_type="comprehensive_chart",
            status="pending",
            message="综合图表生成任务已创建"
        )
    except Exception as e:
        logger.error(f"Error creating comprehensive chart task: {str(e)}")
        raise HTTPException(status_code=500, detail=f"创建任务失败: {str(e)}")


# ============ 文本生成API ============

@router.post("/news-summary", response_model=TaskResponse, summary="生成新闻内容概括")
async def create_news_summary(request: NewsSummaryRequest):
    """
    生成新闻内容概括（≤100字）
    
    - **keyword**: 关键词
    - **start_time**: 开始时间
    - **end_time**: 结束时间
    - **news_content**: 所有相关新闻内容
    """
    try:
        task_id = await task_manager.create_task(
            task_type="news_summary",
            params=request.model_dump(mode='json')
        )
        return TaskResponse(
            task_id=task_id,
            task_type="news_summary",
            status="pending",
            message="新闻内容概括生成任务已创建"
        )
    except Exception as e:
        logger.error(f"Error creating news summary task: {str(e)}")
        raise HTTPException(status_code=500, detail=f"创建任务失败: {str(e)}")


@router.post("/media-analysis", response_model=TaskResponse, summary="生成媒体新闻分析")
async def create_media_analysis(request: MediaAnalysisRequest):
    """
    生成媒体新闻分析（≤200字）
    
    - **keyword**: 关键词
    - **start_time**: 开始时间
    - **end_time**: 结束时间
    - **news_content**: 所有相关新闻内容
    """
    try:
        task_id = await task_manager.create_task(
            task_type="media_analysis",
            params=request.model_dump(mode='json')
        )
        return TaskResponse(
            task_id=task_id,
            task_type="media_analysis",
            status="pending",
            message="媒体新闻分析生成任务已创建"
        )
    except Exception as e:
        logger.error(f"Error creating media analysis task: {str(e)}")
        raise HTTPException(status_code=500, detail=f"创建任务失败: {str(e)}")


@router.post("/keyword-summary", response_model=TaskResponse, summary="整合单关键词新闻概括")
async def create_keyword_summary(request: KeywordSummaryRequest):
    """
    整合多个时段的新闻概括（单关键词）
    
    - **keyword**: 关键词
    - **start_time**: 开始时间
    - **end_time**: 结束时间
    - **summaries**: 各个时段的新闻概括列表
    """
    try:
        task_id = await task_manager.create_task(
            task_type="keyword_summary",
            params=request.model_dump(mode='json')
        )
        return TaskResponse(
            task_id=task_id,
            task_type="keyword_summary",
            status="pending",
            message="单关键词新闻概括整合任务已创建"
        )
    except Exception as e:
        logger.error(f"Error creating keyword summary task: {str(e)}")
        raise HTTPException(status_code=500, detail=f"创建任务失败: {str(e)}")


@router.post("/keyword-analysis", response_model=TaskResponse, summary="整合单关键词新闻分析")
async def create_keyword_analysis(request: KeywordAnalysisRequest):
    """
    整合多个时段的新闻分析（单关键词）
    
    - **keyword**: 关键词
    - **start_time**: 开始时间
    - **end_time**: 结束时间
    - **analyses**: 各个时段的新闻分析列表
    """
    try:
        task_id = await task_manager.create_task(
            task_type="keyword_analysis",
            params=request.model_dump(mode='json')
        )
        return TaskResponse(
            task_id=task_id,
            task_type="keyword_analysis",
            status="pending",
            message="单关键词新闻分析整合任务已创建"
        )
    except Exception as e:
        logger.error(f"Error creating keyword analysis task: {str(e)}")
        raise HTTPException(status_code=500, detail=f"创建任务失败: {str(e)}")


@router.post("/comprehensive-analysis", response_model=TaskResponse, summary="生成综合分析")
async def create_comprehensive_analysis(request: ComprehensiveAnalysisRequest):
    """
    生成综合分析（多关键词对比分析）
    
    - **keywords**: 关键词列表
    - **start_time**: 开始时间
    - **end_time**: 结束时间
    - **keyword_analyses**: 各关键词的分析结果
    """
    try:
        task_id = await task_manager.create_task(
            task_type="comprehensive_analysis",
            params=request.model_dump(mode='json')
        )
        return TaskResponse(
            task_id=task_id,
            task_type="comprehensive_analysis",
            status="pending",
            message="综合分析生成任务已创建"
        )
    except Exception as e:
        logger.error(f"Error creating comprehensive analysis task: {str(e)}")
        raise HTTPException(status_code=500, detail=f"创建任务失败: {str(e)}")


@router.post("/report-summary", response_model=TaskResponse, summary="生成报告摘要")
async def create_report_summary(request: ReportSummaryRequest):
    """
    生成报告摘要
    
    - **keywords**: 关键词列表
    - **start_time**: 开始时间
    - **end_time**: 结束时间
    - **summaries**: 各关键词的新闻概括
    - **comprehensive_analysis**: 综合分析内容
    """
    try:
        task_id = await task_manager.create_task(
            task_type="report_summary",
            params=request.model_dump(mode='json')
        )
        return TaskResponse(
            task_id=task_id,
            task_type="report_summary",
            status="pending",
            message="报告摘要生成任务已创建"
        )
    except Exception as e:
        logger.error(f"Error creating report summary task: {str(e)}")
        raise HTTPException(status_code=500, detail=f"创建任务失败: {str(e)}")


# ============ 综合报表API ============

@router.post("/report/generate", response_model=ReportGenerateResponse, summary="生成综合报表")
async def generate_report(request: ReportGenerateRequest):
    """
    生成综合报表（包含所有关键词的图表和分析）
    
    - **user_id**: 用户ID
    - **config_id**: 配置ID
    - **keywords**: 关键词列表
    - **start_time**: 开始时间
    - **end_time**: 结束时间
    """
    try:
        # TODO: 实现综合报表生成逻辑
        # 这里需要协调多个任务的执行和结果汇总
        return ReportGenerateResponse(
            report_id=1,
            status="processing",
            message="综合报表生成中"
        )
    except Exception as e:
        logger.error(f"Error generating report: {str(e)}")
        raise HTTPException(status_code=500, detail=f"生成报表失败: {str(e)}")


@router.get("/report/{report_id}", response_model=ReportQueryResponse, summary="查询报表")
async def query_report(report_id: int):
    """
    查询报表详情
    
    - **report_id**: 报表ID
    """
    try:
        # TODO: 实现报表查询逻辑
        return ReportQueryResponse(
            report_id=report_id,
            user_id=1,
            config_id=1,
            report_time="2025-08-03 10:00:00",
            image_oss_path=None,
            report_text=None,
            report_oss_path=None,
            push_status=0,
            create_time="2025-08-03 10:00:00",
            update_time="2025-08-03 10:00:00"
        )
    except Exception as e:
        logger.error(f"Error querying report: {str(e)}")
        raise HTTPException(status_code=500, detail=f"查询报表失败: {str(e)}")


# ============ 任务查询API ============

@router.get("/task/{task_id}", response_model=TaskDetailResponse, summary="查询单个任务")
async def query_task(task_id: str):
    """
    查询单个任务的状态和结果
    
    - **task_id**: 任务ID
    """
    try:
        task_info = await task_manager.query_task(task_id)
        if not task_info:
            raise HTTPException(status_code=404, detail="任务不存在")
        
        return TaskDetailResponse(**task_info)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error querying task: {str(e)}")
        raise HTTPException(status_code=500, detail=f"查询任务失败: {str(e)}")


@router.post("/tasks/query", response_model=Dict[str, Any], summary="批量查询任务（总查询接口）")
async def batch_query_tasks(task_ids: List[str]):
    """
    批量查询任务的状态和结果（总查询接口）
    
    - **task_ids**: 任务ID列表
    """
    try:
        result = await task_manager.batch_query_tasks(task_ids)
        return result
    except Exception as e:
        logger.error(f"Error batch querying tasks: {str(e)}")
        raise HTTPException(status_code=500, detail=f"批量查询任务失败: {str(e)}")


# ============ 初始化任务处理器 ============

def init_handlers():
    """初始化所有任务处理器"""
    task_manager.register_handler("trend_chart", TrendChartHandler.execute)
    task_manager.register_handler("source_pie", SourcePieHandler.execute)
    task_manager.register_handler("word_cloud", WordCloudHandler.execute)
    task_manager.register_handler("news_summary", NewsSummaryHandler.execute)
    task_manager.register_handler("media_analysis", MediaAnalysisHandler.execute)
    task_manager.register_handler("keyword_summary", KeywordSummaryHandler.execute)
    task_manager.register_handler("keyword_analysis", KeywordAnalysisHandler.execute)
    task_manager.register_handler("comprehensive_chart", ComprehensiveChartHandler.execute)
    task_manager.register_handler("comprehensive_analysis", ComprehensiveAnalysisHandler.execute)
    task_manager.register_handler("report_summary", ReportSummaryHandler.execute)
    
    logger.info("All task handlers initialized successfully")


# 在模块加载时自动初始化处理器
init_handlers()
