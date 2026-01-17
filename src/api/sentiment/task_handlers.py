"""
异步任务处理器
实现各种图片和文本生成的具体逻辑
"""
import os
import io
import jieba
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端
import matplotlib.pyplot as plt
from wordcloud import WordCloud
from typing import Dict, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class TrendChartHandler:
    """舆情走势图生成处理器"""
    
    @staticmethod
    async def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """
        生成舆情走势图
        
        Args:
            params: 包含 keyword, start_time, end_time, event_list
            
        Returns:
            Dict: 包含图片OSS路径
        """
        keyword = params.get('keyword')
        event_list = params.get('event_list', [])
        
        try:
            # 创建图表
            fig, ax = plt.subplots(figsize=(12, 6))
            
            # 解析事件数据
            event_names = [event.get('event', '') for event in event_list]
            event_times = [datetime.strptime(event.get('time', ''), '%Y-%m-%d %H:%M:%S') 
                          for event in event_list]
            
            # 绘制散点图
            ax.scatter(event_times, range(len(event_names)), s=100, alpha=0.6)
            
            # 设置标签
            ax.set_yticks(range(len(event_names)))
            ax.set_yticklabels(event_names)
            ax.set_xlabel('时间')
            ax.set_ylabel('事件')
            ax.set_title(f'"{keyword}" 舆情走势')
            
            # 格式化时间轴
            ax.tick_params(axis='x', rotation=45)
            plt.tight_layout()
            
            # 保存到内存
            img_buffer = io.BytesIO()
            plt.savefig(img_buffer, format='png', dpi=150, bbox_inches='tight')
            img_buffer.seek(0)
            
            # 上传到对象存储
            oss_url = await TaskHandlers._upload_to_oss(
                img_buffer, 
                f"trend_chart_{keyword}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            )
            
            plt.close()
            
            return {
                'success': True,
                'image_oss_url': oss_url,
                'chart_type': 'trend_chart'
            }
            
        except Exception as e:
            logger.error(f"Error generating trend chart: {str(e)}")
            raise


class SourcePieHandler:
    """信息来源分布饼图生成处理器"""
    
    @staticmethod
    async def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """
        生成信息来源分布饼图
        
        Args:
            params: 包含 keyword, start_time, end_time, source_data
            
        Returns:
            Dict: 包含图片OSS路径
        """
        keyword = params.get('keyword')
        source_data = params.get('source_data', {})
        
        try:
            # 创建饼图
            fig, ax = plt.subplots(figsize=(10, 8))
            
            sources = list(source_data.keys())
            proportions = list(source_data.values())
            
            # 设置中文字体
            plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
            plt.rcParams['axes.unicode_minus'] = False
            
            # 绘制饼图
            wedges, texts, autotexts = ax.pie(
                proportions,
                labels=sources,
                autopct='%1.1f%%',
                startangle=90,
                colors=plt.cm.Set3(range(len(sources)))
            )
            
            ax.set_title(f'"{keyword}" 信息来源分布')
            
            # 保存到内存
            img_buffer = io.BytesIO()
            plt.savefig(img_buffer, format='png', dpi=150, bbox_inches='tight')
            img_buffer.seek(0)
            
            # 上传到对象存储
            oss_url = await TaskHandlers._upload_to_oss(
                img_buffer,
                f"source_pie_{keyword}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            )
            
            plt.close()
            
            return {
                'success': True,
                'image_oss_url': oss_url,
                'chart_type': 'source_pie'
            }
            
        except Exception as e:
            logger.error(f"Error generating source pie chart: {str(e)}")
            raise


class WordCloudHandler:
    """词云图生成处理器"""
    
    @staticmethod
    async def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """
        生成词云图
        
        Args:
            params: 包含 keyword, start_time, end_time, word_freq
            
        Returns:
            Dict: 包含图片OSS路径
        """
        keyword = params.get('keyword')
        word_freq = params.get('word_freq', {})
        
        try:
            # 创建词云图
            fig, ax = plt.subplots(figsize=(12, 8))
            
            # 生成词云
            wordcloud = WordCloud(
                width=800,
                height=600,
                background_color='white',
                font_path=None,  # 需要配置中文字体路径
                max_words=50,
                relative_scaling=0.5,
                colormap='viridis'
            ).generate_from_frequencies(word_freq)
            
            ax.imshow(wordcloud, interpolation='bilinear')
            ax.axis('off')
            ax.set_title(f'"{keyword}" 词云分析')
            
            # 保存到内存
            img_buffer = io.BytesIO()
            plt.savefig(img_buffer, format='png', dpi=150, bbox_inches='tight')
            img_buffer.seek(0)
            
            # 上传到对象存储
            oss_url = await TaskHandlers._upload_to_oss(
                img_buffer,
                f"word_cloud_{keyword}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            )
            
            plt.close()
            
            return {
                'success': True,
                'image_oss_url': oss_url,
                'chart_type': 'word_cloud'
            }
            
        except Exception as e:
            logger.error(f"Error generating word cloud: {str(e)}")
            raise


class NewsSummaryHandler:
    """新闻内容概括生成处理器"""
    
    @staticmethod
    async def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """
        生成新闻内容概括
        
        Args:
            params: 包含 keyword, start_time, end_time, news_content
            
        Returns:
            Dict: 包含生成的概括文本
        """
        keyword = params.get('keyword')
        news_content = params.get('news_content', '')
        
        try:
            # 构建提示词
            prompt = f"""请用中文简洁客观地概括以下新闻内容，要求：
1. 仅保留核心事实和关键信息，不添加观点、评价、形容词，禁止出现"据报道""据悉"等冗余词；
2. 字数严格不超过100字。

以下是新闻内容：
{news_content[:2000]}  # 限制输入长度
"""
            
            # 调用大模型API
            summary = await TaskHandlers._call_llm(prompt)
            
            # 确保不超过100字
            if len(summary) > 100:
                summary = summary[:100]
            
            return {
                'success': True,
                'generated_text': summary,
                'text_length': len(summary)
            }
            
        except Exception as e:
            logger.error(f"Error generating news summary: {str(e)}")
            raise


class MediaAnalysisHandler:
    """媒体新闻分析生成处理器"""
    
    @staticmethod
    async def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """
        生成媒体新闻分析
        
        Args:
            params: 包含 keyword, start_time, end_time, news_content
            
        Returns:
            Dict: 包含生成的分析文本
        """
        keyword = params.get('keyword')
        news_content = params.get('news_content', '')
        
        try:
            # 构建提示词
            prompt = f"""你是一名舆情分析师。请基于以下新闻内容，用中文对以下新闻进行深度分析，要求：
1. 只提取媒体立场、报道角度、事实焦点与潜在影响；
2. 不出现主观评价或形容词堆砌；
3. 禁止出现"我认为""应该"等主观句式；
4. 字数严格不超过200字。

以下是新闻内容：
{news_content[:2000]}  # 限制输入长度
"""
            
            # 调用大模型API
            analysis = await TaskHandlers._call_llm(prompt)
            
            # 确保不超过200字
            if len(analysis) > 200:
                analysis = analysis[:200]
            
            return {
                'success': True,
                'generated_text': analysis,
                'text_length': len(analysis)
            }
            
        except Exception as e:
            logger.error(f"Error generating media analysis: {str(e)}")
            raise


class KeywordSummaryHandler:
    """单关键词新闻概括整合处理器"""
    
    @staticmethod
    async def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """
        整合多个时段的新闻概括
        
        Args:
            params: 包含 keyword, start_time, end_time, summaries
            
        Returns:
            Dict: 包含整合后的概括
        """
        keyword = params.get('keyword')
        summaries = params.get('summaries', [])
        
        try:
            # 拼接所有概括
            combined_text = '\n'.join([f"- {s}" for s in summaries])
            
            # 构建提示词
            prompt = f"""请用中文简洁客观地整合以下关于"{keyword}"的多个时段新闻概括，要求：
1. 仅保留核心事实和关键信息，不添加观点、评价；
2. 按时间顺序或重要性排序；
3. 字数严格不超过100字。

以下是各时段概括：
{combined_text}
"""
            
            # 调用大模型API
            integrated_summary = await TaskHandlers._call_llm(prompt)
            
            # 确保不超过100字
            if len(integrated_summary) > 100:
                integrated_summary = integrated_summary[:100]
            
            return {
                'success': True,
                'generated_text': integrated_summary,
                'text_length': len(integrated_summary)
            }
            
        except Exception as e:
            logger.error(f"Error integrating keyword summary: {str(e)}")
            raise


class KeywordAnalysisHandler:
    """单关键词新闻分析整合处理器"""
    
    @staticmethod
    async def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """
        整合多个时段的新闻分析
        
        Args:
            params: 包含 keyword, start_time, end_time, analyses
            
        Returns:
            Dict: 包含整合后的分析
        """
        keyword = params.get('keyword')
        analyses = params.get('analyses', [])
        
        try:
            # 拼接所有分析
            combined_text = '\n'.join([f"- {a}" for a in analyses])
            
            # 构建提示词
            prompt = f"""你是一名舆情分析师。请基于以下关于"{keyword}"的多个时段分析，用中文进行深度整合分析，要求：
1. 提取媒体立场变化、报道角度演进、事实焦点与影响趋势；
2. 不出现主观评价；
3. 字数严格不超过200字。

以下是各时段分析：
{combined_text}
"""
            
            # 调用大模型API
            integrated_analysis = await TaskHandlers._call_llm(prompt)
            
            # 确保不超过200字
            if len(integrated_analysis) > 200:
                integrated_analysis = integrated_analysis[:200]
            
            return {
                'success': True,
                'generated_text': integrated_analysis,
                'text_length': len(integrated_analysis)
            }
            
        except Exception as e:
            logger.error(f"Error integrating keyword analysis: {str(e)}")
            raise


class ComprehensiveChartHandler:
    """综合图表生成处理器"""
    
    @staticmethod
    async def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """
        生成综合分析图表（多关键词对比）
        
        Args:
            params: 包含 keywords, start_time, end_time, chart_data
            
        Returns:
            Dict: 包含图片OSS路径
        """
        keywords = params.get('keywords', [])
        chart_data = params.get('chart_data', {})
        
        try:
            # 创建综合图表
            fig, axes = plt.subplots(2, 2, figsize=(16, 12))
            
            # 这里可以根据chart_data绘制不同类型的对比图表
            # 例如：多关键词热度对比、多关键词来源分布对比等
            
            fig.suptitle('综合分析图表', fontsize=16, fontweight='bold')
            
            # 保存到内存
            img_buffer = io.BytesIO()
            plt.savefig(img_buffer, format='png', dpi=150, bbox_inches='tight')
            img_buffer.seek(0)
            
            # 上传到对象存储
            oss_url = await TaskHandlers._upload_to_oss(
                img_buffer,
                f"comprehensive_chart_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            )
            
            plt.close()
            
            return {
                'success': True,
                'image_oss_url': oss_url,
                'chart_type': 'comprehensive_chart'
            }
            
        except Exception as e:
            logger.error(f"Error generating comprehensive chart: {str(e)}")
            raise


class ComprehensiveAnalysisHandler:
    """综合分析生成处理器"""
    
    @staticmethod
    async def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """
        生成综合分析（多关键词对比分析）
        
        Args:
            params: 包含 keywords, start_time, end_time, keyword_analyses
            
        Returns:
            Dict: 包含生成的综合分析
        """
        keywords = params.get('keywords', [])
        keyword_analyses = params.get('keyword_analyses', {})
        
        try:
            # 构建分析文本
            combined_text = '\n'.join([f"{k}: {keyword_analyses.get(k, '')}" for k in keywords])
            
            # 构建提示词
            prompt = f"""你是一名资深舆情分析师。请基于以下多个关键词的分析内容，用中文进行综合深度分析，要求：
1. 提取整体舆情趋势、各关键词关联性、共同关注点与差异；
2. 识别潜在风险与机会；
3. 不出现主观评价；
4. 字数严格不超过300字。

以下是各关键词分析：
{combined_text}
"""
            
            # 调用大模型API
            comprehensive_analysis = await TaskHandlers._call_llm(prompt)
            
            return {
                'success': True,
                'generated_text': comprehensive_analysis,
                'text_length': len(comprehensive_analysis)
            }
            
        except Exception as e:
            logger.error(f"Error generating comprehensive analysis: {str(e)}")
            raise


class ReportSummaryHandler:
    """报告摘要生成处理器"""
    
    @staticmethod
    async def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """
        生成报告摘要
        
        Args:
            params: 包含 keywords, start_time, end_time, summaries, comprehensive_analysis
            
        Returns:
            Dict: 包含生成的报告摘要
        """
        keywords = params.get('keywords', [])
        summaries = params.get('summaries', {})
        comprehensive_analysis = params.get('comprehensive_analysis', '')
        
        try:
            # 构建摘要文本
            summary_text = '\n'.join([f"{k}: {summaries.get(k, '')}" for k in keywords])
            
            # 构建提示词
            prompt = f"""请基于以下信息生成舆情报告摘要，要求：
1. 突出核心事件和趋势；
2. 简明扼要，逻辑清晰；
3. 字数严格控制在150-200字。

各关键词新闻概括：
{summary_text}

综合分析：
{comprehensive_analysis}
"""
            
            # 调用大模型API
            report_summary = await TaskHandlers._call_llm(prompt)
            
            # 确保在150-200字
            if len(report_summary) < 150:
                report_summary = report_summary + "（详细分析见正文）"
            elif len(report_summary) > 200:
                report_summary = report_summary[:200]
            
            return {
                'success': True,
                'generated_text': report_summary,
                'text_length': len(report_summary)
            }
            
        except Exception as e:
            logger.error(f"Error generating report summary: {str(e)}")
            raise


class TaskHandlers:
    """任务处理器集合类"""
    
    @staticmethod
    async def _upload_to_oss(file_buffer: io.BytesIO, filename: str) -> str:
        """
        上传文件到对象存储
        
        Args:
            file_buffer: 文件字节流
            filename: 文件名
            
        Returns:
            str: OSS URL
        """
        # TODO: 实现对象存储上传逻辑
        # 使用 integration-s3-storage 集成
        # 这里返回模拟URL
        return f"https://your-oss-bucket.com/{filename}"
    
    @staticmethod
    async def _call_llm(prompt: str) -> str:
        """
        调用大语言模型
        
        Args:
            prompt: 提示词
            
        Returns:
            str: 模型返回结果
        """
        # TODO: 实现大模型调用逻辑
        # 使用 integration-doubao-seed 集成
        # 这里返回模拟结果
        return "模拟生成的文本内容"
