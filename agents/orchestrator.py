"""
Orchestrator Agent - Coordinates the entire content pipeline
Manages sequential and parallel agent execution
"""
from typing import Dict, Any, Callable
import asyncio
from concurrent.futures import ThreadPoolExecutor
import logging

from agents.research_agent import ResearchAgent
from agents.blog_writer_agent import BlogWriterAgent
from agents.seo_optimizer_agent import SEOOptimizerAgent
from agents.video_script_agent import VideoScriptAgent
from agents.social_media_agent import SocialMediaAgent
from agents.quality_checker_agent import QualityCheckerAgent
from utils.state import PipelineState

logger = logging.getLogger(__name__)


class PipelineOrchestrator:
    """
    Orchestrates the entire content generation pipeline
    Manages agent execution flow and state
    """
    
    def __init__(self):
        """Initialize all agents in the pipeline"""
        self.research_agent = ResearchAgent()
        self.blog_writer_agent = BlogWriterAgent()
        self.seo_optimizer_agent = SEOOptimizerAgent()
        self.video_script_agent = VideoScriptAgent()
        self.social_media_agent = SocialMediaAgent()
        self.quality_checker_agent = QualityCheckerAgent()
        
        logger.info("Pipeline Orchestrator initialized")
    
    def run_pipeline(
        self, 
        state: PipelineState,
        progress_callback: Callable[[str, float], None] = None
    ) -> PipelineState:
        """
        Execute the complete content generation pipeline
        
        Args:
            state: PipelineState with input parameters
            progress_callback: Optional callback for progress updates
            
        Returns:
            Updated PipelineState with all outputs
        """
        try:
            logger.info(f"Starting pipeline for topic: {state.topic}")
            
            # Step 1: Research (20% progress)
            self._update_progress(state, progress_callback, "Research", 10)
            research_result = self.research_agent.run({
                "topic": state.topic,
                "target_audience": state.target_audience
            })
            
            if research_result.get("error"):
                raise Exception(f"Research failed: {research_result['error']}")
            
            state.research_data = research_result
            state.add_execution_time("research", research_result["_metadata"]["execution_time"])
            self._update_progress(state, progress_callback, "Research Complete", 20)
            
            # Step 2: Blog Writing (40% progress)
            self._update_progress(state, progress_callback, "Writing Blog", 25)
            blog_result = self.blog_writer_agent.run({
                "research_data": research_result,
                "topic": state.topic,
                "tone": state.tone,
                "target_audience": state.target_audience,
                "word_count": state.word_count
            })
            
            if blog_result.get("error"):
                raise Exception(f"Blog writing failed: {blog_result['error']}")
            
            state.blog_post = blog_result["blog_post"]
            blog_title = blog_result.get("title", state.topic)
            state.add_execution_time("blog_writer", blog_result["_metadata"]["execution_time"])
            self._update_progress(state, progress_callback, "Blog Complete", 40)
            
            # Step 3: SEO Optimization (55% progress)
            self._update_progress(state, progress_callback, "Optimizing SEO", 45)
            seo_result = self.seo_optimizer_agent.run({
                "blog_post": state.blog_post,
                "topic": state.topic,
                "title": blog_title
            })
            
            if seo_result.get("error"):
                raise Exception(f"SEO optimization failed: {seo_result['error']}")
            
            state.seo_metadata = seo_result
            state.add_execution_time("seo_optimizer", seo_result["_metadata"]["execution_time"])
            self._update_progress(state, progress_callback, "SEO Complete", 55)
            
            # Step 4: Parallel Repurposing (75% progress)
            self._update_progress(state, progress_callback, "Creating Video & Social", 60)
            
            # Run video and social agents in parallel
            video_result, social_result = self._run_parallel_agents(
                state.blog_post,
                state.topic,
                blog_title
            )
            
            if not video_result.get("error"):
                state.video_script = video_result["video_script"]
                state.add_execution_time("video_script", video_result["_metadata"]["execution_time"])
            
            if not social_result.get("error"):
                state.social_media_posts = social_result["social_media_posts"]
                state.add_execution_time("social_media", social_result["_metadata"]["execution_time"])
            
            self._update_progress(state, progress_callback, "Content Repurposed", 75)
            
            # Step 5: Quality Check (90% progress)
            self._update_progress(state, progress_callback, "Checking Quality", 80)
            quality_result = self.quality_checker_agent.run({
                "blog_post": state.blog_post,
                "research_data": state.research_data,
                "seo_metadata": state.seo_metadata,
                "video_script": state.video_script,
                "social_media_posts": state.social_media_posts
            })
            
            if not quality_result.get("error"):
                state.quality_report = quality_result
                state.add_execution_time("quality_checker", quality_result["_metadata"]["execution_time"])
            
            self._update_progress(state, progress_callback, "Quality Check Complete", 90)
            
            # Extract sources from research
            if "sources" in state.research_data:
                state.sources_used = state.research_data["sources"]
            
            # Mark pipeline as complete
            state.mark_complete()
            self._update_progress(state, progress_callback, "Pipeline Complete", 100)
            
            logger.info(f"Pipeline completed successfully in {state.get_total_time():.2f}s")
            
            return state
            
        except Exception as e:
            logger.error(f"Pipeline failed: {str(e)}")
            state.mark_error(str(e))
            if progress_callback:
                progress_callback("Error", state.progress)
            raise
    
    def _run_parallel_agents(
        self, 
        blog_post: str, 
        topic: str, 
        title: str
    ) -> tuple:
        """
        Run video and social media agents in parallel
        
        Returns:
            Tuple of (video_result, social_result)
        """
        with ThreadPoolExecutor(max_workers=2) as executor:
            # Submit both tasks
            video_future = executor.submit(
                self.video_script_agent.run,
                {"blog_post": blog_post, "topic": topic, "title": title}
            )
            social_future = executor.submit(
                self.social_media_agent.run,
                {"blog_post": blog_post, "topic": topic, "title": title}
            )
            
            # Wait for both to complete
            video_result = video_future.result()
            social_result = social_future.result()
        
        return video_result, social_result
    
    def _update_progress(
        self, 
        state: PipelineState,
        callback: Callable,
        step: str,
        progress: float
    ):
        """Update pipeline progress"""
        state.update_progress(step, progress)
        if callback:
            callback(step, progress)
        logger.info(f"Progress: {progress}% - {step}")