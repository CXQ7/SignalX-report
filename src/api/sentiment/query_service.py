"""
任务查询服务
提供增强的任务查询和统计功能
"""
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import and_, func

from src.storage.database.db import get_session
from src.storage.database.shared.sentiment_model import Task
from src.storage.database.shared.sentiment_schema import TaskStatus

logger = logging.getLogger(__name__)


class QueryService:
    """任务查询服务"""
    
    @staticmethod
    def get_task_statistics(days: int = 7) -> Dict[str, Any]:
        """
        获取任务统计信息
        
        Args:
            days: 统计最近几天的数据
            
        Returns:
            Dict: 统计信息
        """
        db = get_session()
        try:
            since = datetime.now() - timedelta(days=days)
            
            # 总任务数
            total = db.query(func.count(Task.id)).filter(
                Task.create_time >= since
            ).scalar()
            
            # 各状态任务数
            pending = db.query(func.count(Task.id)).filter(
                and_(
                    Task.create_time >= since,
                    Task.status == TaskStatus.PENDING.value
                )
            ).scalar()
            
            processing = db.query(func.count(Task.id)).filter(
                and_(
                    Task.create_time >= since,
                    Task.status == TaskStatus.PROCESSING.value
                )
            ).scalar()
            
            success = db.query(func.count(Task.id)).filter(
                and_(
                    Task.create_time >= since,
                    Task.status == TaskStatus.SUCCESS.value
                )
            ).scalar()
            
            failed = db.query(func.count(Task.id)).filter(
                and_(
                    Task.create_time >= since,
                    Task.status == TaskStatus.FAILED.value
                )
            ).scalar()
            
            # 成功率
            success_rate = (success / total * 100) if total > 0 else 0
            
            # 平均处理时长（秒）
            completed_tasks = db.query(Task).filter(
                and_(
                    Task.create_time >= since,
                    Task.status.in_([TaskStatus.SUCCESS.value, TaskStatus.FAILED.value]),
                    Task.finish_time.isnot(None)
                )
            ).all()
            
            avg_duration = 0
            if completed_tasks:
                total_duration = sum(
                    (task.finish_time - task.create_time).total_seconds()
                    for task in completed_tasks
                )
                avg_duration = total_duration / len(completed_tasks)
            
            return {
                'period': f'{days}天',
                'statistics': {
                    'total': total,
                    'pending': pending,
                    'processing': processing,
                    'success': success,
                    'failed': failed,
                    'success_rate': round(success_rate, 2),
                    'avg_duration_seconds': round(avg_duration, 2)
                }
            }
            
        finally:
            db.close()
    
    @staticmethod
    def get_tasks_by_type(task_type: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        按类型查询任务
        
        Args:
            task_type: 任务类型
            limit: 返回数量限制
            
        Returns:
            List: 任务列表
        """
        db = get_session()
        try:
            tasks = db.query(Task).filter(
                Task.task_type == task_type
            ).order_by(Task.create_time.desc()).limit(limit).all()
            
            return [
                {
                    'task_id': task.task_id,
                    'task_type': task.task_type,
                    'status': task.status,
                    'result': task.result,
                    'create_time': task.create_time.isoformat(),
                    'finish_time': task.finish_time.isoformat() if task.finish_time else None
                }
                for task in tasks
            ]
            
        finally:
            db.close()
    
    @staticmethod
    def get_failed_tasks(limit: int = 20) -> List[Dict[str, Any]]:
        """
        获取失败的任务列表
        
        Args:
            limit: 返回数量限制
            
        Returns:
            List: 失败任务列表
        """
        db = get_session()
        try:
            tasks = db.query(Task).filter(
                Task.status == TaskStatus.FAILED.value
            ).order_by(Task.create_time.desc()).limit(limit).all()
            
            return [
                {
                    'task_id': task.task_id,
                    'task_type': task.task_type,
                    'error_message': task.error_message,
                    'retry_count': task.retry_count,
                    'create_time': task.create_time.isoformat(),
                    'finish_time': task.finish_time.isoformat() if task.finish_time else None
                }
                for task in tasks
            ]
            
        finally:
            db.close()
    
    @staticmethod
    def get_task_progress(task_ids: List[str]) -> Dict[str, Any]:
        """
        获取任务进度（批量查询的增强版）
        
        Args:
            task_ids: 任务ID列表
            
        Returns:
            Dict: 任务进度信息
        """
        db = get_session()
        try:
            tasks = db.query(Task).filter(Task.task_id.in_(task_ids)).all()
            
            # 按任务类型分组统计
            type_stats = {}
            for task in tasks:
                if task.task_type not in type_stats:
                    type_stats[task.task_type] = {
                        'total': 0,
                        'pending': 0,
                        'processing': 0,
                        'success': 0,
                        'failed': 0
                    }
                
                type_stats[task.task_type]['total'] += 1
                type_stats[task.task_type][task.status] += 1
            
            # 计算总体进度
            total_tasks = len(tasks)
            completed_tasks = sum(
                1 for task in tasks 
                if task.status in [TaskStatus.SUCCESS.value, TaskStatus.FAILED.value]
            )
            
            overall_progress = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
            
            return {
                'task_ids': task_ids,
                'total': total_tasks,
                'completed': completed_tasks,
                'progress_percent': round(overall_progress, 2),
                'by_type': type_stats,
                'tasks': [
                    {
                        'task_id': task.task_id,
                        'task_type': task.task_type,
                        'status': task.status,
                        'result': task.result if task.status == TaskStatus.SUCCESS.value else None,
                        'error_message': task.error_message if task.status == TaskStatus.FAILED.value else None
                    }
                    for task in tasks
                ]
            }
            
        finally:
            db.close()
    
    @staticmethod
    def retry_failed_task(task_id: str) -> bool:
        """
        重试失败的任务
        
        Args:
            task_id: 任务ID
            
        Returns:
            bool: 是否成功重试
        """
        db = get_session()
        try:
            task = db.query(Task).filter(Task.task_id == task_id).first()
            if not task:
                return False
            
            if task.status != TaskStatus.FAILED.value:
                return False
            
            # 重置任务状态
            task.status = TaskStatus.PENDING.value
            task.retry_count += 1
            task.error_message = None
            task.update_time = datetime.now()
            
            db.commit()
            
            # 重新执行任务
            from src.api.sentiment.task_manager import task_manager
            import asyncio
            asyncio.create_task(task_manager._execute_task(task_id))
            
            return True
            
        except Exception as e:
            logger.error(f"Error retrying task: {str(e)}")
            return False
        finally:
            db.close()
    
    @staticmethod
    def delete_old_tasks(days: int = 30) -> int:
        """
        删除旧任务数据
        
        Args:
            days: 保留最近几天的数据
            
        Returns:
            int: 删除的任务数量
        """
        db = get_session()
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            # 删除旧的任务记录
            deleted = db.query(Task).filter(
                Task.create_time < cutoff_date,
                Task.status == TaskStatus.SUCCESS.value
            ).delete()
            
            db.commit()
            
            logger.info(f"Deleted {deleted} old tasks")
            return deleted
            
        except Exception as e:
            logger.error(f"Error deleting old tasks: {str(e)}")
            return 0
        finally:
            db.close()


# 全局查询服务实例
query_service = QueryService()
