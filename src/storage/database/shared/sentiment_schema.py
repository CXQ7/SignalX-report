"""
舆情分析系统API Schema定义
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum


class TaskStatus(int, Enum):
    """任务状态枚举"""
    PENDING = 0  # 待处理
    PROCESSING = 1  # 处理中
    SUCCESS = 2  # 成功
    FAILED = 3  # 失败
    
    @classmethod
    def from_value(cls, value: int) -> str:
        """将整数状态值转换为字符串"""
        for status in cls:
            if status.value == value:
                return status.name.lower()
        return "unknown"


class TaskType(str, Enum):
    """任务类型枚举"""
    TREND_CHART = "trend_chart"  # 舆情走势图
    SOURCE_PIE = "source_pie"  # 信息来源分布饼图
    WORD_CLOUD = "word_cloud"  # 词云图
    NEWS_SUMMARY = "news_summary"  # 新闻内容概括
    MEDIA_ANALYSIS = "media_analysis"  # 媒体新闻分析
    KEYWORD_SUMMARY = "keyword_summary"  # 单关键词新闻概括整合
    KEYWORD_ANALYSIS = "keyword_analysis"  # 单关键词新闻分析整合
    COMPREHENSIVE_CHART = "comprehensive_chart"  # 综合图表
    COMPREHENSIVE_ANALYSIS = "comprehensive_analysis"  # 综合分析
    REPORT_SUMMARY = "report_summary"  # 报告摘要


# ============ 通用响应模型 ============

class TaskResponse(BaseModel):
    """任务创建响应"""
    task_id: str = Field(..., description="任务唯一标识")
    task_type: str = Field(..., description="任务类型")
    status: str = Field(..., description="任务状态")
    message: str = Field(default="任务已创建", description="提示信息")


class TaskDetailResponse(BaseModel):
    """任务详情响应"""
    task_id: str = Field(..., description="任务唯一标识")
    task_type: str = Field(..., description="任务类型")
    status: str = Field(..., description="任务状态")
    params: Dict[str, Any] = Field(default={}, description="任务参数")
    result: Optional[Dict[str, Any]] = Field(default=None, description="任务结果")
    error_message: Optional[str] = Field(default=None, description="错误信息")
    retry_count: int = Field(default=0, description="重试次数")
    create_time: datetime = Field(..., description="创建时间")
    update_time: datetime = Field(..., description="更新时间")
    finish_time: Optional[datetime] = Field(default=None, description="完成时间")


class BatchTaskQueryResponse(BaseModel):
    """批量任务查询响应"""
    task_id: str = Field(..., description="任务唯一标识")
    task_type: str = Field(..., description="任务类型")
    status: str = Field(..., description="任务状态")
    result: Optional[Dict[str, Any]] = Field(default=None, description="任务结果")
    error_message: Optional[str] = Field(default=None, description="错误信息")


# ============ 各生成任务的请求模型 ============

class TrendChartRequest(BaseModel):
    """舆情走势图生成请求"""
    keyword: str = Field(..., description="关键词")
    start_time: datetime = Field(..., description="开始时间")
    end_time: datetime = Field(..., description="结束时间")
    event_list: List[Dict[str, Any]] = Field(..., description="事件列表 [{'event': '事件A', 'time': '2025-08-03 04:44:44'}]")


class SourcePieRequest(BaseModel):
    """信息来源分布饼图生成请求"""
    keyword: str = Field(..., description="关键词")
    start_time: datetime = Field(..., description="开始时间")
    end_time: datetime = Field(..., description="结束时间")
    source_data: Dict[str, float] = Field(..., description="来源数据 {'渠道A': 0.4, '渠道B': 0.3}")


class WordCloudRequest(BaseModel):
    """词云图生成请求"""
    keyword: str = Field(..., description="关键词")
    start_time: datetime = Field(..., description="开始时间")
    end_time: datetime = Field(..., description="结束时间")
    word_freq: Dict[str, float] = Field(..., description="词频数据 {'词A': 0.6, '词B': 0.5}")


class NewsSummaryRequest(BaseModel):
    """新闻内容概括生成请求"""
    keyword: str = Field(..., description="关键词")
    start_time: datetime = Field(..., description="开始时间")
    end_time: datetime = Field(..., description="结束时间")
    news_content: str = Field(..., description="所有相关新闻内容")


class MediaAnalysisRequest(BaseModel):
    """媒体新闻分析生成请求"""
    keyword: str = Field(..., description="关键词")
    start_time: datetime = Field(..., description="开始时间")
    end_time: datetime = Field(..., description="结束时间")
    news_content: str = Field(..., description="所有相关新闻内容")


class KeywordSummaryRequest(BaseModel):
    """单关键词新闻概括整合请求"""
    keyword: str = Field(..., description="关键词")
    start_time: datetime = Field(..., description="开始时间")
    end_time: datetime = Field(..., description="结束时间")
    summaries: List[str] = Field(..., description="各个时段的新闻概括列表")


class KeywordAnalysisRequest(BaseModel):
    """单关键词新闻分析整合请求"""
    keyword: str = Field(..., description="关键词")
    start_time: datetime = Field(..., description="开始时间")
    end_time: datetime = Field(..., description="结束时间")
    analyses: List[str] = Field(..., description="各个时段的新闻分析列表")


class ComprehensiveChartRequest(BaseModel):
    """综合图表生成请求"""
    keywords: List[str] = Field(..., description="关键词列表")
    start_time: datetime = Field(..., description="开始时间")
    end_time: datetime = Field(..., description="结束时间")
    chart_data: Dict[str, Any] = Field(..., description="图表数据")


class ComprehensiveAnalysisRequest(BaseModel):
    """综合分析生成请求"""
    keywords: List[str] = Field(..., description="关键词列表")
    start_time: datetime = Field(..., description="开始时间")
    end_time: datetime = Field(..., description="结束时间")
    keyword_analyses: Dict[str, str] = Field(..., description="各关键词的分析结果 {'keyword1': '分析内容'}")


class ReportSummaryRequest(BaseModel):
    """报告摘要生成请求"""
    keywords: List[str] = Field(..., description="关键词列表")
    start_time: datetime = Field(..., description="开始时间")
    end_time: datetime = Field(..., description="结束时间")
    summaries: Dict[str, str] = Field(..., description="各关键词的新闻概括")
    comprehensive_analysis: str = Field(..., description="综合分析内容")


# ============ 各生成任务的响应模型 ============

class ImageGenerationResponse(BaseModel):
    """图片生成响应"""
    task_id: str = Field(..., description="任务ID")
    status: str = Field(..., description="任务状态")
    image_oss_url: Optional[str] = Field(default=None, description="图片OSS路径")
    error_message: Optional[str] = Field(default=None, description="错误信息")


class TextGenerationResponse(BaseModel):
    """文本生成响应"""
    task_id: str = Field(..., description="任务ID")
    status: str = Field(..., description="任务状态")
    generated_text: Optional[str] = Field(default=None, description="生成的文本内容")
    error_message: Optional[str] = Field(default=None, description="错误信息")


# ============ 综合报表相关模型 ============

class ReportGenerateRequest(BaseModel):
    """生成综合报表请求"""
    user_id: int = Field(..., description="用户ID")
    config_id: int = Field(..., description="配置ID")
    keywords: List[str] = Field(..., description="关键词列表")
    start_time: datetime = Field(..., description="开始时间")
    end_time: datetime = Field(..., description="结束时间")


class ReportGenerateResponse(BaseModel):
    """生成综合报表响应"""
    report_id: int = Field(..., description="报表ID")
    status: str = Field(..., description="处理状态")
    message: str = Field(..., description="提示信息")


class ReportQueryResponse(BaseModel):
    """报表查询响应"""
    report_id: int = Field(..., description="报表ID")
    user_id: int = Field(..., description="用户ID")
    config_id: int = Field(..., description="配置ID")
    report_time: datetime = Field(..., description="报表时间")
    image_oss_path: Optional[str] = Field(default=None, description="图片集合OSS路径")
    report_text: Optional[Dict[str, Any]] = Field(default=None, description="报告文字内容")
    report_oss_path: Optional[str] = Field(default=None, description="报告OSS路径")
    push_status: int = Field(..., description="推送状态")
    create_time: datetime = Field(..., description="创建时间")
    update_time: datetime = Field(..., description="更新时间")
