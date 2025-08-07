import os
from typing import Dict, List, Optional, Any
from crewai import Crew, Process
import logging
from datetime import datetime

from agents import ArticleAgents
from tasks import ArticleTasks
from seo_optimizer import SEOOptimizer
from web_scraper_bs import BeautifulSoupScraper
from web_scraper_serper import SerperScraper
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ArticleGenerator:
    """Main class for AI-powered article generation and optimization"""

    def __init__(self, config: Dict):
        self.config = config
        self.agents = ArticleAgents()
        self.seo_optimizer = SEOOptimizer()

        # Initialize web scraper based on configuration
        if config.get("search_method") == "serper":
            if not os.getenv("SERPER_API_KEY"):
                raise ValueError("Serper API key is required for Serper search method")
            self.web_scraper = SerperScraper()
        else:
            self.web_scraper = BeautifulSoupScraper()

        # Validate API keys
        self._validate_api_keys()

        logger.info(
            f"ArticleGenerator initialized with {config.get('search_method', 'beautifulsoup')} search method"
        )

    def _validate_api_keys(self):
        """Validate required API keys are present"""
        required_keys = ["OPENAI_API_KEY", "GEMINI_API_KEY"]
        missing_keys = []

        for key in required_keys:
            if not os.getenv(key):
                missing_keys.append(key)

        if self.config.get("search_method") == "serper" and not os.getenv(
            "SERPER_API_KEY"
        ):
            missing_keys.append("SERPER_API_KEY")

        if missing_keys:
            raise ValueError(f"Missing required API keys: {', '.join(missing_keys)}")

    def generate_article(self) -> Dict[str, Any]:
        """
        Generate a complete article with SEO optimization

        Returns:
            Dictionary containing the generated article and analysis
        """
        try:
            logger.info(
                f"Starting article generation for topic: {self.config.get('topic')}"
            )

            # Step 1: Research the topic
            research_data = self._conduct_research()

            # Step 2: Set up CrewAI agents and tasks
            crew_result = self._run_crew_workflow(research_data)

            # Step 3: Perform SEO analysis
            seo_analysis = self._perform_seo_analysis(crew_result)

            # Step 4: Generate additional content (meta, images)
            additional_content = self._generate_additional_content(crew_result)

            # Step 5: Compile final result
            final_result = self._compile_final_result(
                crew_result, seo_analysis, additional_content, research_data
            )

            logger.info("Article generation completed successfully")
            return final_result

        except Exception as e:
            logger.error(f"Error in article generation: {e}")
            return {
                "error": str(e),
                "status": "failed",
                "timestamp": datetime.now().isoformat(),
            }

    def _conduct_research(self) -> List[Dict]:
        """Conduct research using web scraping"""
        try:
            logger.info("Conducting research...")

            topic = self.config.get("topic", "")
            keywords = self.config.get("keywords", [])

            # Research the topic using the configured web scraper
            research_data = self.web_scraper.research_topic(
                topic=topic, keywords=keywords, num_sources=5
            )

            logger.info(f"Research completed with {len(research_data)} sources")
            return research_data

        except Exception as e:
            logger.error(f"Error in research: {e}")
            return []

    def _run_crew_workflow(self, research_data: List[Dict]) -> Dict:
        """Run the CrewAI workflow for article generation"""
        try:
            logger.info("Running CrewAI workflow...")

            # Initialize agents
            research_agent = self.agents.research_agent()
            writer_agent = self.agents.content_writer_agent()
            seo_agent = self.agents.seo_specialist_agent()
            editor_agent = self.agents.editor_agent()

            # Create tasks
            research_task = ArticleTasks.research_task(
                agent=research_agent,
                topic=self.config.get("topic", ""),
                keywords=self.config.get("keywords", []),
                research_data=research_data,
            )

            writing_task = ArticleTasks.writing_task(
                agent=writer_agent, config=self.config
            )

            seo_task = ArticleTasks.seo_optimization_task(
                agent=seo_agent,
                article_content="",  # Will be populated by CrewAI
                config=self.config,
            )

            editing_task = ArticleTasks.editing_task(
                agent=editor_agent,
                article_content="",  # Will be populated by CrewAI
                seo_analysis="",  # Will be populated by CrewAI
                config=self.config,
            )

            # Create and run crew
            crew = Crew(
                agents=[research_agent, writer_agent, seo_agent, editor_agent],
                tasks=[research_task, writing_task, seo_task, editing_task],
                process=Process.sequential,
                verbose=True,
                memory=True,
            )

            # Execute the workflow
            result = crew.kickoff()

            logger.info("CrewAI workflow completed")
            return {
                "crew_output": str(result),
                "research_output": research_task.output
                if hasattr(research_task, "output")
                else "",
                "writing_output": writing_task.output
                if hasattr(writing_task, "output")
                else "",
                "seo_output": seo_task.output if hasattr(seo_task, "output") else "",
                "editing_output": editing_task.output
                if hasattr(editing_task, "output")
                else "",
            }

        except Exception as e:
            logger.error(f"Error in CrewAI workflow: {e}")
            # Fallback: Generate article using direct LLM calls
            return self._fallback_generation(research_data)

    def _fallback_generation(self, research_data: List[Dict]) -> Dict:
        """Fallback article generation if CrewAI fails"""
        try:
            logger.info("Using fallback generation method...")

            # Simple article generation using research data
            research_summary = self._summarize_research(research_data)

            article_content = self._generate_simple_article(research_summary)

            return {"crew_output": article_content, "fallback_used": True}

        except Exception as e:
            logger.error(f"Error in fallback generation: {e}")
            return {"error": "Failed to generate article"}

    def _summarize_research(self, research_data: List[Dict]) -> str:
        """Summarize research data for article generation"""
        summary = "Research Summary:\n\n"

        for i, data in enumerate(research_data, 1):
            summary += f"{i}. {data.get('title', 'Unknown Source')}\n"
            summary += f"   URL: {data.get('url', 'N/A')}\n"
            content = data.get("content", "")[:500]
            summary += f"   Key Points: {content}...\n\n"

        return summary

    def _generate_simple_article(self, research_summary: str) -> str:
        """Generate a simple article using research summary"""
        topic = self.config.get("topic", "")
        keywords = ", ".join(self.config.get("keywords", []))
        word_count = self.config.get("max_words", 1500)
        tone = self.config.get("tone", "professional")

        article = f"""
# {topic}: A Comprehensive Guide

## Introduction

{topic} has become increasingly important in today's digital landscape. This comprehensive guide explores the latest trends, insights, and practical applications related to {topic}.

## Current Trends and Developments

Based on recent research and industry analysis, {topic} continues to evolve rapidly. Key developments include:

- Emerging technologies and methodologies
- Market growth and adoption rates  
- Industry best practices and standards
- Future predictions and opportunities

## Key Insights

{research_summary}

## Best Practices and Recommendations

To succeed with {topic}, consider the following best practices:

1. Stay updated with latest trends
2. Implement proven strategies
3. Monitor performance metrics
4. Adapt to changing requirements

## Future Outlook

The future of {topic} looks promising with continued innovation and growth expected. Organizations should prepare for upcoming changes and opportunities.

## Conclusion

{topic} presents significant opportunities for those who understand its complexities and stay current with developments. By following best practices and staying informed, you can leverage {topic} for success.

Keywords integrated: {keywords}
Word count: Approximately {word_count} words
Tone: {tone}
"""

        return article

    def _perform_seo_analysis(self, crew_result: Dict) -> Dict:
        """Perform comprehensive SEO analysis"""
        try:
            logger.info("Performing SEO analysis...")

            # Extract article content from crew result
            article_content = self._extract_article_content(crew_result)
            title = self._extract_title(crew_result)

            if not article_content:
                logger.warning("No article content found for SEO analysis")
                return {}

            # Perform SEO analysis
            seo_analysis = self.seo_optimizer.analyze_content(
                content=article_content,
                title=title,
                keywords=self.config.get("keywords", []),
                meta_description="",
            )

            logger.info(
                f"SEO analysis completed with score: {seo_analysis.get('seo_score', 0)}"
            )
            return seo_analysis

        except Exception as e:
            logger.error(f"Error in SEO analysis: {e}")
            return {}

    def _generate_additional_content(self, crew_result: Dict) -> Dict:
        """Generate additional content like meta descriptions and image suggestions"""
        try:
            logger.info("Generating additional content...")

            article_content = self._extract_article_content(crew_result)

            additional_content = {}

            # Generate meta description
            if self.config.get("include_meta", True):
                meta_description = self._generate_meta_description(article_content)
                additional_content["meta_description"] = meta_description

            # Generate image suggestions
            if self.config.get("include_images", True):
                image_suggestions = self._generate_image_suggestions(article_content)
                additional_content["image_suggestions"] = image_suggestions

            # Generate social media content
            social_content = self._generate_social_content(article_content)
            additional_content["social_content"] = social_content

            return additional_content

        except Exception as e:
            logger.error(f"Error generating additional content: {e}")
            return {}

    def _generate_meta_description(self, article_content: str) -> str:
        """Generate meta description from article content"""
        try:
            # Extract first paragraph or sentence
            paragraphs = article_content.split("\n\n")
            first_paragraph = paragraphs[0] if paragraphs else article_content

            # Clean up the text
            first_paragraph = first_paragraph.strip()
            if first_paragraph.startswith("#"):
                # Skip title, get next paragraph
                first_paragraph = (
                    paragraphs[1] if len(paragraphs) > 1 else article_content
                )

            # Include primary keyword if available
            keywords = self.config.get("keywords", [])
            if keywords and keywords[0].lower() not in first_paragraph.lower():
                first_paragraph = f"{keywords[0]} - {first_paragraph}"

            # Limit to 160 characters
            if len(first_paragraph) > 160:
                first_paragraph = first_paragraph[:157] + "..."

            return first_paragraph

        except Exception as e:
            logger.error(f"Error generating meta description: {e}")
            return ""

    def _generate_image_suggestions(self, article_content: str) -> List[str]:
        """Generate image suggestions based on article content"""
        try:
            topic = self.config.get("topic", "")
            keywords = self.config.get("keywords", [])

            suggestions = [
                f"Featured image showing {topic} concept with modern design",
                f"Infographic illustrating key points about {topic}",
                f"Professional photo related to {keywords[0] if keywords else topic}",
                f"Chart or graph showing {topic} statistics and trends",
                f"Behind-the-scenes image of {topic} implementation",
            ]

            return suggestions[:5]

        except Exception as e:
            logger.error(f"Error generating image suggestions: {e}")
            return []

    def _generate_social_content(self, article_content: str) -> Dict:
        """Generate social media content variations"""
        try:
            topic = self.config.get("topic", "")

            social_content = {
                "linkedin": f"Dive deep into {topic} with our latest comprehensive guide. Discover key insights and practical strategies.",
                "twitter": f"Everything you need to know about {topic} in one comprehensive guide 🧵",
                "facebook": f"New article alert! We've created the ultimate guide to {topic}. Check it out!",
                "instagram": f"Unlocking the secrets of {topic} ✨ Link in bio for the full guide!",
            }

            return social_content

        except Exception as e:
            logger.error(f"Error generating social content: {e}")
            return {}

    def _extract_article_content(self, crew_result: Dict) -> str:
        """Extract article content from crew result"""
        try:
            # Try different keys to find the content
            content_keys = ["editing_output", "writing_output", "crew_output"]

            for key in content_keys:
                if key in crew_result and crew_result[key]:
                    return str(crew_result[key])

            return ""

        except Exception as e:
            logger.error(f"Error extracting article content: {e}")
            return ""

    def _extract_title(self, crew_result: Dict) -> str:
        """Extract title from crew result"""
        try:
            content = self._extract_article_content(crew_result)

            # Look for title in markdown format
            lines = content.split("\n")
            for line in lines:
                if line.startswith("# ") or line.startswith("TITLE:"):
                    return line.replace("#", "").replace("TITLE:", "").strip()

            # Fallback to topic
            return self.config.get("topic", "Article Title")

        except Exception as e:
            logger.error(f"Error extracting title: {e}")
            return self.config.get("topic", "Article Title")

    def _compile_final_result(
        self,
        crew_result: Dict,
        seo_analysis: Dict,
        additional_content: Dict,
        research_data: List[Dict],
    ) -> Dict:
        """Compile the final result with all generated content"""
        try:
            article_content = self._extract_article_content(crew_result)
            title = self._extract_title(crew_result)

            # Calculate keyword usage
            keywords_used = []
            for keyword in self.config.get("keywords", []):
                if keyword.lower() in article_content.lower():
                    keywords_used.append(keyword)

            final_result = {
                "title": title,
                "article": article_content,
                "meta_description": additional_content.get("meta_description", ""),
                "image_suggestions": additional_content.get("image_suggestions", []),
                "social_content": additional_content.get("social_content", {}),
                "seo_analysis": seo_analysis,
                "seo_score": seo_analysis.get("seo_score", 0),
                "readability": seo_analysis.get("readability", {}).get(
                    "level", "Unknown"
                ),
                "keywords_used": keywords_used,
                "word_count": len(article_content.split()) if article_content else 0,
                "research_data": research_data,
                "generation_config": self.config,
                "timestamp": datetime.now().isoformat(),
                "status": "success",
            }

            # Add crew workflow details
            if "fallback_used" in crew_result:
                final_result["generation_method"] = "fallback"
            else:
                final_result["generation_method"] = "crewai"

            return final_result

        except Exception as e:
            logger.error(f"Error compiling final result: {e}")
            return {
                "error": str(e),
                "status": "failed",
                "timestamp": datetime.now().isoformat(),
            }

    def generate_trending_content(self, category: str = "technology") -> Dict:
        """Generate content based on trending topics"""
        try:
            logger.info(f"Generating trending content for category: {category}")

            # Get trending topics
            trending_topics = self.web_scraper.get_trending_topics(category)

            if not trending_topics:
                return {"error": "No trending topics found"}

            # Select top trending topic
            top_topic = trending_topics[0]
            topic_title = top_topic.get("title", category)

            # Update config with trending topic
            trending_config = self.config.copy()
            trending_config.update(
                {
                    "topic": topic_title,
                    "keywords": [category, "trends", "2025"],
                    "article_type": "news article",
                }
            )

            # Generate article
            generator = ArticleGenerator(trending_config)
            result = generator.generate_article()

            # Add trending metadata
            result["trending_source"] = top_topic
            result["trending_category"] = category

            return result

        except Exception as e:
            logger.error(f"Error generating trending content: {e}")
            return {"error": str(e)}

    def close(self):
        """Clean up resources"""
        try:
            if hasattr(self.web_scraper, "close"):
                self.web_scraper.close()
            logger.info("ArticleGenerator closed successfully")
        except Exception as e:
            logger.error(f"Error closing ArticleGenerator: {e}")


# Utility functions
def validate_config(config: Dict) -> bool:
    """Validate configuration parameters"""
    required_fields = ["topic", "keywords"]

    for field in required_fields:
        if field not in config or not config[field]:
            logger.error(f"Missing required config field: {field}")
            return False

    return True


def create_default_config() -> Dict:
    """Create default configuration"""
    return {
        "topic": "",
        "keywords": [],
        "tone": "professional",
        "target_audience": "general readers",
        "article_type": "blog post",
        "max_words": 1500,
        "seo_focus": "high",
        "include_images": True,
        "include_meta": True,
        "search_method": "beautifulsoup",
    }
