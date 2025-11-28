"""
Social Media Agent - Creates platform-specific social posts
Repurposes content for multiple social platforms
"""
from typing import Dict, Any
from agents.base_agent import BaseAgent
from config.settings import settings


class SocialMediaAgent(BaseAgent):
    """
    Generates social media content for multiple platforms
    Adapts content style for each platform's best practices
    """
    
    def __init__(self):
        super().__init__(name="Social Media Agent")
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create social media posts from blog content
        
        Args:
            input_data: Must contain 'blog_post' and 'topic'
            
        Returns:
            Dict with posts for different platforms
        """
        blog_post = input_data.get("blog_post", "")
        topic = input_data.get("topic", "")
        title = input_data.get("title", topic)
        
        if not blog_post:
            raise ValueError("Blog post is required")
        
        self.log(f"Creating social media posts for: {topic}")
        
        # Build social media prompt
        social_prompt = self._build_social_prompt(blog_post, topic, title)
        
        system_prompt = """You are a social media expert specializing in content repurposing. 
You understand:
- Platform-specific best practices
- Optimal post lengths and formats
- Hashtag strategies
- Engagement tactics
- Visual content suggestions

Create compelling social posts that drive engagement and traffic."""
        
        # Generate social media content
        social_content = self.call_gemini(
            prompt=social_prompt,
            system_prompt=system_prompt,
            temperature=0.8,
            max_tokens=3072
        )
        
        # Parse into platform-specific posts
        social_posts = self._parse_social_content(social_content, topic)
        
        return {
            "social_media_posts": social_posts,
            "platforms": list(social_posts.keys())
        }
    
    def _build_social_prompt(self, blog_post: str, topic: str, title: str) -> str:
        """Build prompt for social media content generation"""
        
        # Extract key points from blog
        lines = blog_post.split('\n')
        key_points = []
        for line in lines[:50]:  # Check first 50 lines
            if line.strip().startswith(('-', '•', '*')) or line.strip()[0:2] in ['1.', '2.', '3.']:
                key_points.append(line.strip().lstrip('-•*0123456789. '))
                if len(key_points) >= 5:
                    break
        
        key_points_text = '\n'.join([f"- {point}" for point in key_points[:5]])
        
        # Get first paragraph as summary
        paragraphs = [p.strip() for p in blog_post.split('\n\n') if len(p.strip()) > 100]
        summary = paragraphs[0] if paragraphs else blog_post[:300]
        
        prompt = f"""Create social media posts to promote this blog content:

BLOG TITLE: {title}
TOPIC: {topic}

KEY POINTS FROM BLOG:
{key_points_text}

SUMMARY:
{summary}

Create platform-specific posts for the following:

**1. TWITTER/X THREAD (5-7 tweets)**
- First tweet: Hook with the main insight
- Middle tweets: Key points (1 per tweet)
- Last tweet: Link to full blog + CTA
- Keep each tweet under {settings.TWITTER_MAX_LENGTH} characters
- Use relevant hashtags (2-3 per tweet)
- Make it engaging and quotable

**2. LINKEDIN POST**
- Professional tone
- {settings.LINKEDIN_OPTIMAL_LENGTH}-250 words
- Include compelling hook
- Use white space for readability
- End with thought-provoking question or CTA
- Suggest 3-5 relevant hashtags

**3. INSTAGRAM CAPTION**
- Engaging and visual
- First line must hook attention
- Use emojis strategically
- Include call-to-action
- Suggest 10-15 relevant hashtags
- Mention "link in bio"

**4. FACEBOOK POST**
- Conversational and friendly
- 100-150 words
- Ask engaging question
- Include emoji where appropriate
- Clear call-to-action
- Suggest post formatting

Format each platform clearly with headers. Write engaging, authentic content that drives traffic to the blog."""
        
        return prompt
    
    def _parse_social_content(self, content: str, topic: str) -> Dict[str, str]:
        """Parse social media content into platform-specific posts"""
        
        social_posts = {
            "twitter": "",
            "linkedin": "",
            "instagram": "",
            "facebook": ""
        }
        
        current_platform = None
        current_content = []
        
        lines = content.split('\n')
        
        for line in lines:
            line_lower = line.lower()
            
            # Detect platform sections
            if 'twitter' in line_lower or 'x thread' in line_lower:
                if current_platform and current_content:
                    social_posts[current_platform] = '\n'.join(current_content).strip()
                current_platform = "twitter"
                current_content = []
            elif 'linkedin' in line_lower:
                if current_platform and current_content:
                    social_posts[current_platform] = '\n'.join(current_content).strip()
                current_platform = "linkedin"
                current_content = []
            elif 'instagram' in line_lower:
                if current_platform and current_content:
                    social_posts[current_platform] = '\n'.join(current_content).strip()
                current_platform = "instagram"
                current_content = []
            elif 'facebook' in line_lower:
                if current_platform and current_content:
                    social_posts[current_platform] = '\n'.join(current_content).strip()
                current_platform = "facebook"
                current_content = []
            elif current_platform and line.strip():
                # Skip section headers
                if not any(marker in line for marker in ['**', '##', '===', '---', 'POST']):
                    current_content.append(line)
        
        # Add last platform
        if current_platform and current_content:
            social_posts[current_platform] = '\n'.join(current_content).strip()
        
        # Fallback: create simple posts if parsing failed
        for platform in social_posts:
            if not social_posts[platform]:
                social_posts[platform] = self._create_fallback_post(platform, topic)
        
        return social_posts
    
    def _create_fallback_post(self, platform: str, topic: str) -> str:
        """Create a simple fallback post if parsing fails"""
        
        templates = {
            "twitter": f"🚀 New post: {topic}\n\nCheck out our latest insights on this topic.\n\n#ContentCreation #Blog",
            "linkedin": f"Excited to share our latest post on {topic}!\n\nWe've explored the key trends and insights you need to know.\n\nWhat are your thoughts on this topic?\n\n#LinkedIn #ContentMarketing",
            "instagram": f"📝 New blog post alert!\n\nWe're diving deep into {topic}\n\n✨ Check the link in bio to read more\n\n#blog #content #learning",
            "facebook": f"Hey everyone! 👋\n\nWe just published a new post about {topic}.\n\nCheck it out and let us know what you think! 💭"
        }
        
        return templates.get(platform, f"New post about {topic}!")