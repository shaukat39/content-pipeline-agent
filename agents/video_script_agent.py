"""
Video Script Agent - Converts blog content to video script
Repurposes written content for video format
"""
from typing import Dict, Any
from agents.base_agent import BaseAgent


class VideoScriptAgent(BaseAgent):
    """
    Transforms blog content into YouTube-ready video scripts
    Includes hooks, timestamps, and visual cues
    """
    
    def __init__(self):
        super().__init__(name="Video Script Agent")
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Convert blog post to video script
        
        Args:
            input_data: Must contain 'blog_post' and 'topic'
            
        Returns:
            Dict with video_script and metadata
        """
        blog_post = input_data.get("blog_post", "")
        topic = input_data.get("topic", "")
        title = input_data.get("title", topic)
        
        if not blog_post:
            raise ValueError("Blog post is required")
        
        self.log(f"Converting blog to video script: {topic}")
        
        # Build video script prompt
        script_prompt = self._build_script_prompt(blog_post, topic, title)
        
        system_prompt = """You are a YouTube content creator and scriptwriter. Your scripts are:
- Engaging and conversational
- Structured for visual medium
- Include timing and pacing
- Have strong hooks and CTAs
- Include visual cue suggestions
- Optimized for viewer retention

Create scripts that work well when read aloud and keep viewers engaged."""
        
        # Generate video script
        video_script = self.call_gemini(
            prompt=script_prompt,
            system_prompt=system_prompt,
            temperature=0.7,
            max_tokens=4096
        )
        
        # Estimate video length
        word_count = len(video_script.split())
        estimated_duration = self._estimate_duration(word_count)
        
        return {
            "video_script": video_script,
            "estimated_duration": estimated_duration,
            "word_count": word_count,
            "format": "YouTube"
        }
    
    def _build_script_prompt(self, blog_post: str, topic: str, title: str) -> str:
        """Build prompt for video script generation"""
        
        # Get first 800 words for context
        words = blog_post.split()[:800]
        content_preview = ' '.join(words)
        
        prompt = f"""Convert this blog post into an engaging YouTube video script:

TOPIC: {topic}
BLOG TITLE: {title}

BLOG CONTENT:
{content_preview}...

Create a video script with the following structure:

**[INTRO - 0:00-0:30]**
- Strong hook (first 5-10 seconds must grab attention)
- Brief introduction to the topic
- Why viewers should care
- What they'll learn

**[MAIN CONTENT - 0:30-7:00]**
- Break into 3-5 clear segments
- Each segment: 1-2 minutes
- Include timestamps for each section
- Add [VISUAL CUE] markers for graphics, b-roll, or screen recordings
- Keep language conversational and engaging
- Use rhetorical questions to maintain engagement
- Include transitions between segments

**[CONCLUSION - 7:00-8:00]**
- Quick recap of key points
- Final takeaway or action item
- Strong call-to-action (like, subscribe, comment)

**FORMATTING GUIDELINES:**
- Use [00:00 - 00:30] for timestamps
- Add [VISUAL: description] for visual suggestions
- Write in spoken, conversational tone
- Include pauses where natural: [PAUSE]
- Suggest on-screen text: [TEXT: "Key Point"]
- Mark B-roll opportunities: [B-ROLL: description]

Target video length: 8-10 minutes
Tone: Engaging, informative, conversational

Write the complete video script now:"""
        
        return prompt
    
    def _estimate_duration(self, word_count: int) -> str:
        """
        Estimate video duration based on word count
        Average speaking rate: 150 words per minute
        """
        minutes = word_count / 150
        mins = int(minutes)
        secs = int((minutes - mins) * 60)
        
        return f"{mins}:{secs:02d}"