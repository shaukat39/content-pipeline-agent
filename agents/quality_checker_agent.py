"""
Quality Checker Agent - Validates content quality
Final agent in the pipeline that evaluates all outputs
"""
from typing import Dict, Any
from agents.base_agent import BaseAgent


class QualityCheckerAgent(BaseAgent):
    """
    Evaluates the quality of all generated content
    Provides scores and improvement suggestions
    """
    
    def __init__(self):
        super().__init__(name="Quality Checker Agent")
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate content quality across all outputs
        
        Args:
            input_data: Contains all generated content
            
        Returns:
            Dict with quality scores and recommendations
        """
        blog_post = input_data.get("blog_post", "")
        research_data = input_data.get("research_data", {})
        seo_metadata = input_data.get("seo_metadata", {})
        video_script = input_data.get("video_script", "")
        social_posts = input_data.get("social_media_posts", {})
        
        if not blog_post:
            raise ValueError("Blog post is required for quality check")
        
        self.log("Evaluating content quality...")
        
        # Build quality check prompt
        quality_prompt = self._build_quality_prompt(
            blog_post, research_data, seo_metadata
        )
        
        system_prompt = """You are a content quality auditor. Evaluate content across:
- Factual accuracy
- Writing quality
- Structure and flow
- SEO optimization
- Engagement potential
- Target audience alignment

Provide honest, constructive feedback with specific scores."""
        
        # Get quality evaluation
        quality_response = self.call_gemini(
            prompt=quality_prompt,
            system_prompt=system_prompt,
            temperature=0.3,
            max_tokens=2048
        )
        
        # Parse quality metrics
        quality_report = self._parse_quality_response(quality_response)
        
        # Add automated checks
        automated_checks = self._run_automated_checks(
            blog_post, seo_metadata, video_script, social_posts
        )
        quality_report["automated_checks"] = automated_checks
        
        # Calculate overall score
        overall_score = self._calculate_overall_score(quality_report, automated_checks)
        quality_report["overall_score"] = overall_score
        
        return quality_report
    
    def _build_quality_prompt(
        self, 
        blog_post: str, 
        research_data: Dict[str, Any],
        seo_metadata: Dict[str, Any]
    ) -> str:
        """Build prompt for quality evaluation"""
        
        # Get metrics
        word_count = len(blog_post.split())
        sources_count = len(research_data.get("sources", []))
        
        # Get first 1000 words for analysis
        preview = ' '.join(blog_post.split()[:1000])
        
        prompt = f"""Evaluate the quality of this blog content:

BLOG POST PREVIEW ({word_count} total words):
{preview}...

RESEARCH CONTEXT:
- Number of sources used: {sources_count}
- Key findings: {len(research_data.get('key_findings', []))}

SEO OPTIMIZATION:
- SEO Title: {seo_metadata.get('seo_title', 'N/A')}
- Meta Description: {seo_metadata.get('meta_description', 'N/A')}
- Focus Keywords: {', '.join(seo_metadata.get('focus_keywords', [])[:3])}

Evaluate and score the following (0-100 for each):

**1. Content Quality (0-100)**
- Is the writing clear and engaging?
- Does it provide real value?
- Is the structure logical?

**2. Factual Accuracy (0-100)**
- Does the content appear factually sound?
- Are claims reasonable and well-supported?
- Any red flags or questionable statements?

**3. SEO Optimization (0-100)**
- Is SEO metadata appropriate?
- Are keywords used naturally?
- Is content structured for search engines?

**4. Audience Alignment (0-100)**
- Is the tone appropriate?
- Is the complexity level right?
- Will it resonate with the target audience?

**5. Engagement Potential (0-100)**
- Is it interesting and compelling?
- Does it keep reader attention?
- Strong hook and conclusion?

For each category:
- Provide a score (0-100)
- List 2-3 specific strengths
- List 2-3 specific areas for improvement

Format your response clearly with each category labeled."""
        
        return prompt
    
    def _parse_quality_response(self, response: str) -> Dict[str, Any]:
        """Parse quality evaluation into structured format"""
        
        quality_report = {
            "content_quality": {"score": 0, "strengths": [], "improvements": []},
            "factual_accuracy": {"score": 0, "strengths": [], "improvements": []},
            "seo_optimization": {"score": 0, "strengths": [], "improvements": []},
            "audience_alignment": {"score": 0, "strengths": [], "improvements": []},
            "engagement_potential": {"score": 0, "strengths": [], "improvements": []},
            "raw_evaluation": response
        }
        
        # Simple parsing to extract scores
        lines = response.split('\n')
        current_category = None
        
        for line in lines:
            line_lower = line.lower()
            
            # Detect categories
            if 'content quality' in line_lower:
                current_category = 'content_quality'
            elif 'factual accuracy' in line_lower or 'accuracy' in line_lower:
                current_category = 'factual_accuracy'
            elif 'seo' in line_lower:
                current_category = 'seo_optimization'
            elif 'audience' in line_lower:
                current_category = 'audience_alignment'
            elif 'engagement' in line_lower:
                current_category = 'engagement_potential'
            
            # Extract scores (look for numbers)
            if current_category and any(char.isdigit() for char in line):
                # Try to find a score (0-100)
                import re
                scores = re.findall(r'\b([0-9]{1,3})\b', line)
                for score_str in scores:
                    score = int(score_str)
                    if 0 <= score <= 100 and quality_report[current_category]["score"] == 0:
                        quality_report[current_category]["score"] = score
                        break
        
        # Set default scores if not found
        for category in quality_report:
            if isinstance(quality_report[category], dict) and quality_report[category]["score"] == 0:
                quality_report[category]["score"] = 75  # Default reasonable score
        
        return quality_report
    
    def _run_automated_checks(
        self, 
        blog_post: str, 
        seo_metadata: Dict[str, Any],
        video_script: str,
        social_posts: Dict[str, str]
    ) -> Dict[str, Any]:
        """Run automated quality checks"""
        
        checks = {
            "blog_word_count": len(blog_post.split()),
            "has_headings": bool('##' in blog_post or '# ' in blog_post),
            "has_lists": bool('-' in blog_post or '*' in blog_post),
            "has_seo_title": bool(seo_metadata.get('seo_title')),
            "has_meta_description": bool(seo_metadata.get('meta_description')),
            "has_video_script": bool(video_script),
            "social_platforms_count": len([p for p in social_posts.values() if p]),
            "completeness_score": 0
        }
        
        # Calculate completeness
        total_checks = 7
        passed_checks = sum([
            checks["blog_word_count"] >= 800,
            checks["has_headings"],
            checks["has_lists"],
            checks["has_seo_title"],
            checks["has_meta_description"],
            checks["has_video_script"],
            checks["social_platforms_count"] >= 3
        ])
        
        checks["completeness_score"] = int((passed_checks / total_checks) * 100)
        
        return checks
    
    def _calculate_overall_score(
        self, 
        quality_report: Dict[str, Any],
        automated_checks: Dict[str, Any]
    ) -> int:
        """Calculate overall quality score"""
        
        # Average the category scores
        category_scores = [
            quality_report["content_quality"]["score"],
            quality_report["factual_accuracy"]["score"],
            quality_report["seo_optimization"]["score"],
            quality_report["audience_alignment"]["score"],
            quality_report["engagement_potential"]["score"]
        ]
        
        avg_score = sum(category_scores) / len(category_scores)
        completeness = automated_checks["completeness_score"]
        
        # Weighted average: 70% quality, 30% completeness
        overall = (avg_score * 0.7) + (completeness * 0.3)
        
        return int(overall)