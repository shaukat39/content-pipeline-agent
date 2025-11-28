"""
Blog Writer Agent - Creates comprehensive blog posts
Converts research into engaging written content
"""
from typing import Dict, Any
from agents.base_agent import BaseAgent


class BlogWriterAgent(BaseAgent):
    """
    Creates well-structured, engaging blog posts from research data
    Adapts tone and style based on target audience
    """
    
    def __init__(self):
        super().__init__(name="Blog Writer Agent")
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a blog post from research data
        
        Args:
            input_data: Must contain 'research_data', 'topic', 'tone', 
                       'target_audience', and 'word_count'
            
        Returns:
            Dict with blog_post (markdown), title, and outline
        """
        research_data = input_data.get("research_data", {})
        topic = input_data.get("topic", "")
        tone = input_data.get("tone", "Professional")
        audience = input_data.get("target_audience", "General Audience")
        word_count = input_data.get("word_count", 1500)
        
        if not research_data or not topic:
            raise ValueError("Research data and topic are required")
        
        self.log(f"Writing {word_count}-word blog post on: {topic}")
        
        # Build the blog writing prompt
        blog_prompt = self._build_blog_prompt(
            topic, research_data, tone, audience, word_count
        )
        
        system_prompt = f"""You are an expert content writer and blogger. Your writing is:
- Engaging and well-structured
- {tone} in tone
- Tailored for {audience}
- Well-researched with proper citations
- SEO-friendly with clear headings
- Easy to read with good flow

Create comprehensive, high-quality blog content that provides real value to readers."""
        
        # Generate the blog post
        blog_content = self.call_gemini(
            prompt=blog_prompt,
            system_prompt=system_prompt,
            temperature=0.7,
            max_tokens=8192
        )
        
        # Extract title if present
        title = self._extract_title(blog_content, topic)
        
        return {
            "blog_post": blog_content,
            "title": title,
            "word_count": len(blog_content.split()),
            "tone": tone,
            "audience": audience
        }
    
    def _build_blog_prompt(
        self, 
        topic: str, 
        research_data: Dict[str, Any],
        tone: str,
        audience: str,
        word_count: int
    ) -> str:
        """Build the blog writing prompt with research context"""
        
        # Extract key information from research
        overview = research_data.get("overview", "")
        key_findings = research_data.get("key_findings", [])
        trends = research_data.get("trends", [])
        statistics = research_data.get("statistics", [])
        content_angles = research_data.get("content_angles", [])
        
        # Format research points
        findings_text = "\n".join([f"- {finding}" for finding in key_findings[:7]])
        trends_text = "\n".join([f"- {trend}" for trend in trends[:5]])
        stats_text = "\n".join([f"- {stat}" for stat in statistics[:5]])
        angles_text = "\n".join([f"- {angle}" for angle in content_angles[:5]])
        
        prompt = f"""Write a comprehensive blog post on the topic: "{topic}"

TARGET AUDIENCE: {audience}
TONE: {tone}
TARGET LENGTH: Approximately {word_count} words

RESEARCH CONTEXT:
{overview}

KEY FINDINGS:
{findings_text}

CURRENT TRENDS:
{trends_text}

RELEVANT STATISTICS:
{stats_text}

SUGGESTED CONTENT ANGLES:
{angles_text}

INSTRUCTIONS:
1. Create an attention-grabbing title (use # for markdown H1)
2. Write a compelling introduction that hooks the reader
3. Organize the content into 4-6 main sections with clear H2 headings (##)
4. Use H3 subheadings (###) where appropriate
5. Include the key findings and statistics naturally in your writing
6. Use bullet points and numbered lists to improve readability
7. Add relevant examples or case studies where appropriate
8. Write a strong conclusion with key takeaways
9. End with a call-to-action (CTA)
10. Use markdown formatting throughout

IMPORTANT:
- Write in {tone.lower()} tone appropriate for {audience.lower()}
- Make it engaging and valuable to readers
- Ensure information flows logically
- Cite sources when mentioning specific data or quotes
- Aim for approximately {word_count} words
- Use proper markdown formatting for structure

Write the complete blog post now:"""
        
        return prompt
    
    def _extract_title(self, blog_content: str, topic: str) -> str:
        """Extract the title from the blog content"""
        lines = blog_content.split('\n')
        
        # Look for H1 heading (# Title)
        for line in lines:
            line = line.strip()
            if line.startswith('# '):
                return line.replace('# ', '').strip()
        
        # Fallback: use the topic
        return topic