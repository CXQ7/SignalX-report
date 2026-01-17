"""
异步任务管理器
负责任务的创建、执行、状态管理和结果缓存
"""
import uuid
import asyncio
from typing import Optional, Dict, Any, Callable
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_
import logging

from coze_coding_dev_sdk.database import get_session
from src.storage.database.shared.model import Task
from src.storage.database.shared.sentiment_schema import TaskStatus, TaskType

logger = logging.getLogger(__name__)


class TaskManager:
    """异步任务管理器"""
    
    def __init__(self):
        self._handlers: Dict[str, Callable] = {}
        self._running_tasks: Dict[str, asyncio.Task] = {}
        
    def register_handler(self, task_type: str, handler: Callable):
        """注册任务处理器"""
        self._handlers[task_type] = handler
        logger.info(f"Registered handler for task type: {task_type}")
    
    async def create_task(
        self,
        task_type: str,
        params: Dict[str, Any],
        db: Optional[Session] = None
    ) -> str:
        """
        创建异步任务
        
        Args:
            task_type: 任务类型
            params: 任务参数
            db: 数据库会话
            
        Returns:
            task_id: 任务唯一标识
        """
        # 生成任务ID
        task_id = str(uuid.uuid4())
        
        # 检查是否有相同参数的缓存任务
        cached_task = self._get_cached_task(task_type, params, db)
        if cached_task:
            logger.info(f"Found cached task: {cached_task.task_id}")
            return cached_task.task_id
        
        # 创建新任务
        task = Task(
            task_type=task_type,
            task_id=task_id,
            status=TaskStatus.PENDING.value,
            params=params,
            retry_count=0,
            create_time=datetime.now(),
            update_time=datetime.now()
        )
        
        if db is None:
            db = get_session()
        
        db.add(task)
        db.commit()
        db.refresh(task)
        
        logger.info(f"Created task: {task_id}, type: {task_type}")
        
        # 启动异步任务执行
        asyncio.create_task(self._execute_task(task_id))
        
        return task_id
    
    async def _execute_task(self, task_id: str):
        """执行任务"""
        db = get_session()
        try:
            # 获取任务
            task = db.query(Task).filter(Task.task_id == task_id).first()
            if not task:
                logger.error(f"Task not found: {task_id}")
                return
            
            # 更新状态为处理中
            task.status = TaskStatus.PROCESSING.value
            task.update_time = datetime.now()
            db.commit()
            
            # 获取处理器
            handler = self._handlers.get(task.task_type)
            if not handler:
                raise ValueError(f"No handler registered for task type: {task.task_type}")
            
            # 执行处理器
            logger.info(f"Executing task: {task_id}")
            result = await handler(task.params)
            
            # 更新任务结果
            task.status = TaskStatus.SUCCESS.value
            task.result = result
            task.finish_time = datetime.now()
            task.update_time = datetime.now()
            db.commit()
            
            logger.info(f"Task completed successfully: {task_id}")
            
        except Exception as e:
            logger.error(f"Task failed: {task_id}, error: {str(e)}")
            
            # 更新任务状态为失败
            task = db.query(Task).filter(Task.task_id == task_id).first()
            if task:
                task.status = TaskStatus.FAILED.value
                task.error_message = str(e)
                task.finish_time = datetime.now()
                task.update_time = datetime.now()
                
                # 重试逻辑
                if task.retry_count < 3:
                    task.retry_count += 1
                    task.status = TaskStatus.PENDING.value
                    db.commit()
                    logger.info(f"Retrying task: {task_id}, retry count: {task.retry_count}")
                    asyncio.create_task(self._execute_task(task_id))
                else:
                    db.commit()
                    
        finally:
            db.close()
    
    def _get_cached_task(
        self,
        task_type: str,
        params: Dict[str, Any],
        db: Optional[Session] = None
    ) -> Optional[Task]:
        """
        获取缓存的任务
        
        Args:
            task_type: 任务类型
            params: 任务参数
            db: 数据库会话
            
        Returns:
            Task: 缓存的任务对象，如果没有则返回None
        """
        if db is None:
            db = get_session()
        
        try:
            # 查找最近24小时内相同类型和参数的成功任务
            from sqlalchemy import or_
            
            # 简化缓存策略：匹配task_type和关键字段
            query = db.query(Task).filter(
                and_(
                    Task.task_type == task_type,
                    Task.status == TaskStatus.SUCCESS.value,
                    Task.create_time >= datetime.now() - datetime.timedelta(hours=24)
                )
            )
            
            # 这里可以根据不同的task_type实现更精确的缓存匹配逻辑
            # 例如：对于相同时间范围的数据可以复用
            
            cached_task = query.order_by(Task.create_time.desc()).first()
            
            if cached_task:
                # 简单的参数匹配（可根据需要优化）
                if self._params_match(cached_task.params, params):
                    return cached_task
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting cached task: {str(e)}")
            return None
    
    def _params_match(self, cached_params: Dict[str, Any], new_params: Dict[str, Any]) -> bool:
        """
        判断参数是否匹配
        
        Args:
            cached_params: 缓存的任务参数
            new_params: 新任务参数
            
        Returns:
            bool: 是否匹配
        """
        # 简单实现：匹配关键字段
        key_fields = ['keyword', 'start_time', 'end_time', 'keywords']
        
        for field in key_fields:
            if field in cached_params and field in new_params:
                if cached_params[field] != new_params[field]:
                    return False
        
        return True
    
    async def query_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        """
        查询任务状态和结果
        
        Args:
            task_id: 任务ID
            
        Returns:
            Dict: 任务信息
        """
        db = get_session()
        try:
            task = db.query(Task).filter(Task.task_id == task_id).first()
            if not task:
                return None

            # 将整数状态转换为字符串
            status_str = TaskStatus.from_value(task.status)
            
            return {
                'task_id': task.task_id,
                'task_type': task.task_type,
                'status': status_str,
                'params': task.params,
                'result': task.result,
                'error_message': task.error_message,
                'retry_count': task.retry_count,
                'create_time': task.create_time.isoformat() if task.create_time else None,
                'update_time': task.update_time.isoformat() if task.update_time else None,
                'finish_time': task.finish_time.isoformat() if task.finish_time else None
            }
        finally:
            db.close()
    
    async def batch_query_tasks(self, task_ids: list[str]) -> Dict[str, Any]:
        """
        批量查询任务状态和结果（总查询API）
        
        Args:
            task_ids: 任务ID列表
            
        Returns:
            Dict: 包含所有任务信息的字典
        """
        db = get_session()
        try:
            tasks = db.query(Task).filter(Task.task_id.in_(task_ids)).all()
            
            result = {
                'total': len(task_ids),
                'success': 0,
                'failed': 0,
                'processing': 0,
                'pending': 0,
                'tasks': []
            }
            
            for task in tasks:
                # 将整数状态转换为字符串
                status_str = TaskStatus.from_value(task.status)
                
                task_info = {
                    'task_id': task.task_id,
                    'task_type': task.task_type,
                    'status': status_str,
                    'result': task.result,
                    'error_message': task.error_message
                }
                result['tasks'].append(task_info)
                
                # 统计状态
                if task.status == TaskStatus.SUCCESS.value:
                    result['success'] += 1
                elif task.status == TaskStatus.FAILED.value:
                    result['failed'] += 1
                elif task.status == TaskStatus.PROCESSING.value:
                    result['processing'] += 1
                elif task.status == TaskStatus.PENDING.value:
                    result['pending'] += 1
            
            return result
            
        finally:
            db.close()


# 全局任务管理器实例
task_manager = TaskManager()
