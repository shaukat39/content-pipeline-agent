"""
State management for the content pipeline
Tracks progress and stores intermediate results
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime
import json

@dataclass
class PipelineState:
    """
    Represents the state of the content generation pipeline
    Tracks all intermediate outputs and metadata
    """
    
    # Input parameters
    topic: str = ""
    target_audience: str = "General Audience"
    tone: str = "Professional"
    word_count: int = 1500
    
    # Pipeline status
    current_step: str = "idle"
    progress: float = 0.0
    is_complete: bool = False
    error: Optional[str] = None
    
    # Agent outputs
    research_data: Dict[str, Any] = field(default_factory=dict)
    blog_post: str = ""
    seo_metadata: Dict[str, Any] = field(default_factory=dict)
    video_script: str = ""
    social_media_posts: Dict[str, str] = field(default_factory=dict)
    quality_report: Dict[str, Any] = field(default_factory=dict)
    
    # Metadata
    sources_used: List[Dict[str, str]] = field(default_factory=list)
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    execution_times: Dict[str, float] = field(default_factory=dict)
    
    def update_progress(self, step: str, progress: float):
        """Update current step and progress percentage"""
        self.current_step = step
        self.progress = progress
    
    def add_execution_time(self, agent_name: str, duration: float):
        """Record execution time for an agent"""
        self.execution_times[agent_name] = duration
    
    def get_total_time(self) -> float:
        """Calculate total execution time"""
        if self.start_time and self.end_time:
            return (self.end_time - self.start_time).total_seconds()
        return sum(self.execution_times.values())
    
    def mark_complete(self):
        """Mark pipeline as complete"""
        self.is_complete = True
        self.progress = 100.0
        self.end_time = datetime.now()
    
    def mark_error(self, error_message: str):
        """Mark pipeline as errored"""
        self.error = error_message
        self.end_time = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert state to dictionary for serialization"""
        return {
            "topic": self.topic,
            "target_audience": self.target_audience,
            "tone": self.tone,
            "word_count": self.word_count,
            "current_step": self.current_step,
            "progress": self.progress,
            "is_complete": self.is_complete,
            "error": self.error,
            "blog_post": self.blog_post,
            "seo_metadata": self.seo_metadata,
            "video_script": self.video_script,
            "social_media_posts": self.social_media_posts,
            "quality_report": self.quality_report,
            "sources_used": self.sources_used,
            "execution_times": self.execution_times,
            "total_time": self.get_total_time()
        }
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get pipeline metrics for display"""
        return {
            "time_saved_hours": round(6.5 - (self.get_total_time() / 3600), 2),
            "total_execution_time": round(self.get_total_time(), 2),
            "sources_count": len(self.sources_used),
            "word_count_blog": len(self.blog_post.split()) if self.blog_post else 0,
            "quality_score": self.quality_report.get("overall_score", 0) if self.quality_report else 0
        }


class SessionManager:
    """
    Manages pipeline sessions and state persistence
    In-memory storage for the capstone (can be extended to DB)
    """
    
    def __init__(self):
        self.sessions: Dict[str, PipelineState] = {}
        self.current_session_id: Optional[str] = None
    
    def create_session(self, session_id: str, **kwargs) -> PipelineState:
        """Create a new pipeline session"""
        state = PipelineState(**kwargs)
        state.start_time = datetime.now()
        self.sessions[session_id] = state
        self.current_session_id = session_id
        return state
    
    def get_session(self, session_id: str) -> Optional[PipelineState]:
        """Retrieve a session by ID"""
        return self.sessions.get(session_id)
    
    def get_current_session(self) -> Optional[PipelineState]:
        """Get the current active session"""
        if self.current_session_id:
            return self.sessions.get(self.current_session_id)
        return None
    
    def update_session(self, session_id: str, state: PipelineState):
        """Update an existing session"""
        self.sessions[session_id] = state
    
    def list_sessions(self) -> List[str]:
        """List all session IDs"""
        return list(self.sessions.keys())
    
    def clear_sessions(self):
        """Clear all sessions"""
        self.sessions.clear()
        self.current_session_id = None