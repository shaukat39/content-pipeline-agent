"""
Research Agent - Gathers information using web search
First agent in the pipeline
"""
from typing import Dict, Any
from agents.base_agent import BaseAgent
from config.settings import settings


class ResearchAgent(BaseAgent):
    """
    Conducts web research on a given topic
    Uses Gemini to gather current information
    """

    def __init__(self):
        super().__init__(name="Research Agent")
        self.max_results = settings.MAX_SEARCH_RESULTS

    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute research on the given topic

        Args:
            input_data: Must contain 'topic' key

        Returns:
            Dict with research findings, sources, and key insights
        """
        topic = input_data.get("topic", "")
        audience = input_data.get("target_audience", "General Audience")

        if not topic:
            raise ValueError("Topic is required for research")

        self.log(f"Researching topic: {topic}")

        # Create research prompt
        research_prompt = self._build_research_prompt(topic, audience)

        system_prompt = """You are a professional research assistant. Your job is to:
1. Search for the most current and relevant information on the given topic
2. Identify key trends, statistics, and expert opinions
3. Find credible sources
4. Organize findings in a structured format

Prioritize recent sources (last 6-12 months).
Focus on factual, verifiable information from credible sources."""

        # Call Gemini to perform research
        response = self.call_gemini(
            prompt=research_prompt,
            system_prompt=system_prompt,
            max_tokens=4096
        )

        # Process Gemini response
        research_data = self._parse_research_text(response, topic)

        return research_data

    def _build_research_prompt(self, topic: str, audience: str) -> str:
        """Build the research prompt"""
        return f"""Research the following topic thoroughly: "{topic}"

Target Audience: {audience}

Please conduct comprehensive research and provide:

1. **Overview**: A brief summary of the topic and why it's relevant
2. **Key Findings**: 5-7 main points or insights about this topic
3. **Current Trends**: What's happening recently in this area (last 6 months)
4. **Statistics & Data**: Any relevant numbers, studies, or data points
5. **Expert Opinions**: Notable quotes or perspectives from experts
6. **Content Angles**: 3-5 unique angles or perspectives for creating content

For each finding, note the source. Focus on credible sources like:
- Industry publications
- Research papers
- Expert blogs
- News outlets
- Official reports

Format your response as a structured research brief that can be used to create blog content."""

    def _parse_research_text(self, text: str, topic: str) -> Dict[str, Any]:
        """
        Parse the research text into structured format
        Extracts key sections and organizes them
        """

        lines = text.split('\n')

        research_data = {
            "topic": topic,
            "overview": "",
            "key_findings": [],
            "trends": [],
            "statistics": [],
            "expert_opinions": [],
            "content_angles": [],
            "sources": [],
            "raw_research": text
        }

        current_section = None
        current_content = []

        for line in lines:
            line = line.strip()

            if "overview" in line.lower() and (":" in line or "**" in line):
                current_section = "overview"
                current_content = []
            elif "key finding" in line.lower() and (":" in line or "**" in line):
                current_section = "key_findings"
                current_content = []
            elif "trend" in line.lower() and (":" in line or "**" in line):
                current_section = "trends"
                current_content = []
            elif "statistic" in line.lower() and (":" in line or "**" in line):
                current_section = "statistics"
                current_content = []
            elif "expert" in line.lower() and (":" in line or "**" in line):
                current_section = "expert_opinions"
                current_content = []
            elif "angle" in line.lower() and (":" in line or "**" in line):
                current_section = "content_angles"
                current_content = []
            elif line and current_section:
                if line.startswith(('-', '•', '*', '1.', '2.', '3.', '4.', '5.')):
                    clean_line = line.lstrip('-•*0123456789. ')
                    if clean_line:
                        current_content.append(clean_line)
                elif not any(marker in line.lower() for marker in ['**', '##', '###']):
                    if isinstance(research_data[current_section], list):
                        if current_content:
                            current_content[-1] += " " + line
                        else:
                            current_content.append(line)
                    else:
                        research_data[current_section] += " " + line

            if current_section and isinstance(research_data[current_section], list):
                research_data[current_section] = current_content.copy()

        for key in research_data:
            if isinstance(research_data[key], str):
                research_data[key] = research_data[key].strip()
            elif isinstance(research_data[key], list):
                research_data[key] = [item.strip() for item in research_data[key] if item.strip()]

        self.log(f"Extracted {len(research_data['key_findings'])} key findings")

        return research_data