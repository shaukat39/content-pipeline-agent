"""
SEO Optimizer Agent - Enhances content for search engines
Generates metadata and SEO recommendations
"""
from typing import Dict, Any, List
from agents.base_agent import BaseAgent
from config.settings import settings
import re


class SEOOptimizerAgent(BaseAgent):
    """
    Optimizes blog content for search engines
    Generates SEO metadata and provides optimization suggestions
    """
    
    def __init__(self):
        super().__init__(name="SEO Optimizer Agent")
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate SEO metadata and optimize content
        
        Args:
            input_data: Must contain 'blog_post' and 'topic'
            
        Returns:
            Dict with SEO metadata and recommendations
        """
        blog_post = input_data.get("blog_post", "")
        topic = input_data.get("topic", "")
        title = input_data.get("title", topic)
        
        if not blog_post or not topic:
            raise ValueError("Blog post and topic are required")
        
        self.log(f"Optimizing SEO for: {topic}")
        
        # Generate SEO metadata
        seo_prompt = self._build_seo_prompt(blog_post, topic, title)
        
        system_prompt = """You are an SEO expert specializing in content optimization. 
Your goal is to create compelling, search-engine-friendly metadata that:
- Includes target keywords naturally
- Stays within character limits
- Encourages click-through rates
- Accurately represents the content

Provide practical, actionable SEO recommendations."""
        
        seo_response = self.call_gemini(
            prompt=seo_prompt,
            system_prompt=system_prompt,
            temperature=0.5,
            max_tokens=2048
        )
        
        # Parse SEO response
        seo_data = self._parse_seo_response(seo_response, blog_post, topic)
        
        # Calculate readability metrics
        readability = self._calculate_readability(blog_post)
        seo_data["readability"] = readability
        
        # Extract keywords from content
        keywords = self._extract_keywords(blog_post, topic)
        seo_data["extracted_keywords"] = keywords
        
        return seo_data
    
    def _build_seo_prompt(self, blog_post: str, topic: str, title: str) -> str:
        """Build prompt for SEO optimization"""
        
        # Get first 500 words of blog for context
        words = blog_post.split()[:500]
        preview = ' '.join(words)
        
        prompt = f"""Analyze this blog post and create comprehensive SEO metadata:

TOPIC: {topic}
CURRENT TITLE: {title}

BLOG PREVIEW:
{preview}...

Please provide the following SEO elements:

1. **SEO Title** (50-60 characters): An optimized title that includes the main keyword and is compelling for search results

2. **Meta Description** (150-155 characters): A concise, engaging description that encourages clicks

3. **URL Slug**: A clean, keyword-rich URL slug (use hyphens, lowercase)

4. **Focus Keywords**: 3-5 primary keywords/phrases for this content

5. **Secondary Keywords**: 5-7 related keywords to target

6. **Header Optimization**: Suggestions for improving H2/H3 headings

7. **Content Gaps**: What topics or keywords could be added to improve SEO

8. **Internal Linking Suggestions**: 3-5 relevant topics to link to

9. **Image Alt Text Suggestions**: 3 alt text examples for potential images

Format your response clearly with each section labeled."""
        
        return prompt
    
    def _parse_seo_response(self, response: str, blog_post: str, topic: str) -> Dict[str, Any]:
        """Parse SEO response into structured data"""
        
        seo_data = {
            "seo_title": "",
            "meta_description": "",
            "url_slug": "",
            "focus_keywords": [],
            "secondary_keywords": [],
            "header_suggestions": [],
            "content_gaps": [],
            "internal_linking": [],
            "image_alt_texts": [],
            "recommendations": response
        }
        
        lines = response.split('\n')
        current_section = None
        
        for line in lines:
            line = line.strip()
            
            # Detect sections
            if "seo title" in line.lower() and (":" in line or "**" in line):
                current_section = "seo_title"
            elif "meta description" in line.lower() and (":" in line or "**" in line):
                current_section = "meta_description"
            elif "url slug" in line.lower() and (":" in line or "**" in line):
                current_section = "url_slug"
            elif "focus keyword" in line.lower() and (":" in line or "**" in line):
                current_section = "focus_keywords"
            elif "secondary keyword" in line.lower() and (":" in line or "**" in line):
                current_section = "secondary_keywords"
            elif line and current_section:
                # Extract content
                clean_line = line.lstrip('-•*0123456789. ').strip()
                
                if clean_line and current_section in ["seo_title", "meta_description", "url_slug"]:
                    if not seo_data[current_section]:  # Only take first occurrence
                        # Remove common prefixes
                        for prefix in ["SEO Title:", "Meta Description:", "URL Slug:", "Title:", "Description:", "Slug:"]:
                            if clean_line.startswith(prefix):
                                clean_line = clean_line[len(prefix):].strip()
                        seo_data[current_section] = clean_line.strip('"\'')
                
                elif clean_line and current_section in ["focus_keywords", "secondary_keywords"]:
                    # Handle comma-separated or list items
                    if ',' in clean_line:
                        keywords = [k.strip() for k in clean_line.split(',')]
                        seo_data[current_section].extend(keywords)
                    else:
                        seo_data[current_section].append(clean_line)
        
        # Fallback values if parsing failed
        if not seo_data["seo_title"]:
            seo_data["seo_title"] = topic[:60]
        
        if not seo_data["meta_description"]:
            # Create a simple meta description from topic
            seo_data["meta_description"] = f"Discover everything you need to know about {topic}. Expert insights and practical tips."[:155]
        
        if not seo_data["url_slug"]:
            # Create slug from topic
            seo_data["url_slug"] = re.sub(r'[^a-z0-9]+', '-', topic.lower()).strip('-')
        
        # Ensure keyword lists are not empty
        if not seo_data["focus_keywords"]:
            seo_data["focus_keywords"] = [topic]
        
        return seo_data
    
    def _calculate_readability(self, text: str) -> Dict[str, Any]:
        """
        Calculate basic readability metrics
        Uses simple heuristics (can be enhanced with textstat library)
        """
        words = text.split()
        sentences = text.split('.')
        
        word_count = len(words)
        sentence_count = max(len(sentences), 1)
        avg_words_per_sentence = word_count / sentence_count
        
        # Simplified readability score (0-100)
        # Lower words per sentence = higher score
        readability_score = max(0, min(100, 100 - (avg_words_per_sentence - 15) * 2))
        
        return {
            "word_count": word_count,
            "sentence_count": sentence_count,
            "avg_words_per_sentence": round(avg_words_per_sentence, 1),
            "readability_score": round(readability_score, 1),
            "reading_level": self._get_reading_level(avg_words_per_sentence)
        }
    
    def _get_reading_level(self, avg_words: float) -> str:
        """Determine reading level based on sentence length"""
        if avg_words < 12:
            return "Easy"
        elif avg_words < 18:
            return "Medium"
        else:
            return "Difficult"
    
    def _extract_keywords(self, text: str, topic: str) -> List[str]:
        """
        Extract potential keywords from the content
        Simple frequency-based extraction
        """
        # Remove markdown and special characters
        clean_text = re.sub(r'[#*_`\[\](){}]', '', text.lower())
        
        # Split into words
        words = re.findall(r'\b[a-z]{4,}\b', clean_text)
        
        # Count frequency
        word_freq = {}
        for word in words:
            word_freq[word] = word_freq.get(word, 0) + 1
        
        # Common stop words to exclude
        stop_words = {'this', 'that', 'with', 'from', 'have', 'more', 'will', 'your', 
                      'what', 'when', 'which', 'their', 'about', 'than', 'into', 'they',
                      'been', 'were', 'there', 'these', 'those', 'would', 'could', 'should'}
        
        # Filter and sort
        keywords = [(word, count) for word, count in word_freq.items() 
                   if word not in stop_words and count > 2]
        keywords.sort(key=lambda x: x[1], reverse=True)
        
        # Return top 10
        return [word for word, count in keywords[:10]]