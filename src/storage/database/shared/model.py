from coze_coding_dev_sdk.database import Base

from sqlalchemy import MetaData, BigInteger, DateTime, String, Integer, Text, SmallInteger, JSON
from sqlalchemy.orm import Mapped, mapped_column
from typing import Optional
import datetime

metadata = MetaData()

class Task(Base):
    """异步任务表"""
    __tablename__ = "task"
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True, comment='任务ID')
    task_type: Mapped[str] = mapped_column(String(50), nullable=False, comment='任务类型(trend_chart/source_pie/word_cloud/news_summary/media_analysis/keyword_summary/keyword_analysis/comprehensive_chart/comprehensive_analysis/report_summary)')
    task_id: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True, comment='任务唯一标识UUID')
    status: Mapped[int] = mapped_column(Integer, default=0, comment='任务状态(0-待处理,1-处理中,2-成功,3-失败)')
    params: Mapped[dict] = mapped_column(JSON, comment='任务参数JSON')
    result: Mapped[Optional[dict]] = mapped_column(JSON, comment='任务结果JSON')
    error_message: Mapped[Optional[str]] = mapped_column(Text, comment='错误信息')
    retry_count: Mapped[int] = mapped_column(Integer, default=0, comment='重试次数')
    create_time: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.now, comment='创建时间')
    update_time: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.now, onupdate=datetime.datetime.now, comment='更新时间')
    finish_time: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime, comment='完成时间')
    
    __table_args__ = (
        {'comment': '异步任务表'},
    )


class EventReport(Base):
    """事件报表表"""
    __tablename__ = "event_report"
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True, comment='事件ID')
    keyword: Mapped[str] = mapped_column(String(200), nullable=False, comment='关键词')
    heat: Mapped[float] = mapped_column(Integer, nullable=False, comment='热度值')
    event_time: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False, comment='事件时间')
    record_count: Mapped[int] = mapped_column(Integer, default=0, comment='关联记录数')
    create_time: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.now, comment='创建时间')
    
    __table_args__ = (
        {'comment': '事件报表表'},
    )


class KeywordReport(Base):
    """关键词报表表"""
    __tablename__ = "keyword_report"
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True, comment='ID')
    keyword_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True, comment='关键词ID')
    keyword: Mapped[str] = mapped_column(String(200), nullable=False, comment='关键词')
    start_time: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False, comment='覆盖时段开始')
    end_time: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False, comment='覆盖时段结束')
    event_id_list: Mapped[Optional[str]] = mapped_column(String(200), comment='事件ID集合')
    trend_data: Mapped[Optional[dict]] = mapped_column(JSON, comment='舆情走势图数据')
    source_distribution: Mapped[Optional[dict]] = mapped_column(JSON, comment='信息来源分布数据')
    word_cloud_data: Mapped[Optional[dict]] = mapped_column(JSON, comment='词云图数据')
    news_summary: Mapped[Optional[str]] = mapped_column(String(100), comment='主要新闻内容概括(100字内)')
    media_analysis: Mapped[Optional[str]] = mapped_column(String(200), comment='媒体新闻分析(200字内)')
    create_time: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.now, comment='创建时间')
    update_time: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.now, onupdate=datetime.datetime.now, comment='更新时间')
    
    __table_args__ = (
        {'comment': '关键词报表表'},
    )


class Report(Base):
    """用户报表表"""
    __tablename__ = "report"
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True, comment='ID')
    user_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True, comment='用户ID')
    config_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True, comment='配置ID')
    report_time: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False, comment='报表时间')
    image_oss_path: Mapped[Optional[str]] = mapped_column(String(512), comment='图片集合OSS路径')
    report_text: Mapped[Optional[dict]] = mapped_column(JSON, comment='报告文字内容(JSON格式)')
    report_oss_path: Mapped[Optional[str]] = mapped_column(String(512), comment='报告OSS路径')
    push_status: Mapped[int] = mapped_column(SmallInteger, default=0, comment='推送状态(0-未推送,1-已推送)')
    create_time: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.now, comment='创建时间')
    update_time: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.now, onupdate=datetime.datetime.now, comment='更新时间')
    
    __table_args__ = (
        {'comment': '用户报表表'},
    )


class Record(Base):
    """舆情记录表"""
    __tablename__ = "record"
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True, comment='记录ID')
    keyword: Mapped[str] = mapped_column(String(200), nullable=False, index=True, comment='关键词')
    title: Mapped[str] = mapped_column(String(500), comment='标题')
    content: Mapped[Optional[str]] = mapped_column(Text, comment='内容')
    source: Mapped[str] = mapped_column(String(100), comment='来源渠道')
    publish_time: Mapped[datetime.datetime] = mapped_column(DateTime, comment='发布时间')
    url: Mapped[Optional[str]] = mapped_column(String(1000), comment='原文链接')
    heat: Mapped[float] = mapped_column(Integer, comment='热度值')
    create_time: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.now, comment='创建时间')
    
    __table_args__ = (
        {'comment': '舆情记录表'},
    )

