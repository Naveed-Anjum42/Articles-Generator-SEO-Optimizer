# Fixed agents.py
from crewai import Agent
import os
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
import logging

logger = logging.getLogger(__name__)


class ArticleAgents:
    """CrewAI agents for article generation and optimization"""

    def __init__(self):
        # Initialize LLMs with proper error handling
        try:
            self.openai_llm = ChatOpenAI(
                model="gpt-4o-mini",  # Use more reliable model
                temperature=0.7,
                api_key=os.getenv("OPENAI_API_KEY"),
                max_tokens=4000,
                request_timeout=60,
            )

            self.gemini_llm = ChatGoogleGenerativeAI(
                model="gemini-1.5-flash",  # Use correct model name
                temperature=0.7,
                api_key=os.getenv("GEMINI_API_KEY"),
                max_output_tokens=4000,
                request_timeout=60,
            )
            logger.info("LLMs initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing LLMs: {e}")
            raise

    def research_agent(self) -> Agent:
        """Agent responsible for researching topics and gathering data"""
        return Agent(
            role="Senior Research Analyst",
            goal="Conduct comprehensive research on given topics, gathering the latest trends, data, and insights from reliable sources",
            backstory="""You are a seasoned research analyst with expertise in digital content research. 
            You excel at finding the most current and relevant information on any topic, identifying key trends, 
            and extracting valuable insights from multiple sources. Your research forms the foundation for 
            high-quality content creation.""",
            verbose=True,
            allow_delegation=False,
            llm=self.openai_llm,
            max_iter=5,  # Increased iterations
            max_execution_time=300,  # 5 minutes max
            tools=[],
        )

    def content_writer_agent(self) -> Agent:
        """Agent responsible for writing high-quality articles"""
        return Agent(
            role="Expert Content Writer",
            goal="Create engaging, well-structured, and informative articles that provide value to readers while maintaining excellent readability",
            backstory="""You are a professional content writer with over 10 years of experience in creating 
            compelling articles across various industries. You specialize in transforming research data into 
            engaging narratives that captivate readers while delivering valuable information. Your writing is 
            known for its clarity, depth, and ability to explain complex topics in an accessible manner.""",
            verbose=True,
            allow_delegation=False,
            llm=self.openai_llm,  # Use OpenAI instead of Gemini for stability
            max_iter=5,
            max_execution_time=300,
        )

    def seo_specialist_agent(self) -> Agent:
        """Agent responsible for SEO optimization and keyword integration"""
        return Agent(
            role="SEO Optimization Specialist",
            goal="Optimize content for search engines while maintaining natural readability and user value",
            backstory="""You are an SEO expert with deep knowledge of search engine algorithms and content 
            optimization strategies. You excel at naturally integrating keywords into content, optimizing 
            article structure for search engines, and ensuring content meets the latest SEO best practices. 
            Your expertise helps content rank higher while providing genuine value to users.""",
            verbose=True,
            allow_delegation=False,
            llm=self.openai_llm,
            max_iter=3,
            max_execution_time=180,
        )

    def editor_agent(self) -> Agent:
        """Agent responsible for reviewing and refining content quality"""
        return Agent(
            role="Senior Content Editor",
            goal="Review, refine, and enhance content quality, ensuring accuracy, consistency, and publication readiness",
            backstory="""You are a meticulous content editor with an eye for detail and a passion for 
            excellence. You specialize in reviewing content for accuracy, consistency, tone, and overall 
            quality. Your expertise ensures that every piece of content meets the highest editorial 
            standards and is ready for publication across various platforms.""",
            verbose=True,
            allow_delegation=False,
            llm=self.openai_llm,  # Use OpenAI for consistency
            max_iter=3,
            max_execution_time=180,
        )


# Fixed tasks.py
from crewai import Task
from typing import Dict, List, Any
from config import Config


class ArticleTasks:
    """CrewAI tasks for article generation workflow"""

    @staticmethod
    def research_task(
        agent, topic: str, keywords: List[str], research_data: List[Dict] = None
    ) -> Task:
        """Task for researching the topic and gathering comprehensive data"""

        research_context = ""
        if research_data:
            research_context = "\n\nAvailable Research Data:\n"
            for i, data in enumerate(research_data[:3], 1):  # Limit to 3 sources
                research_context += (
                    f"\n{i}. Source: {data.get('title', 'Unknown')[:100]}...\n"
                )
                research_context += f"   URL: {data.get('url', 'N/A')}\n"
                content_preview = data.get("content", "")[:300]
                research_context += f"   Key Points: {content_preview}...\n"

        description = f"""
        You are conducting research on: "{topic}"
        Keywords to focus on: {", ".join(keywords)}
        
        Based on the available research data and your knowledge, provide:
        1. Current trends and developments (2024-2025)
        2. Key statistics and market data
        3. Expert insights and industry perspectives
        4. Real-world applications and case studies
        5. Challenges and opportunities
        6. Future outlook and predictions
        
        {research_context}
        
        Create a comprehensive research summary that will be used to write a high-quality article.
        Focus on accuracy, relevance, and actionable insights.
        """

        expected_output = """
        A structured research report with:
        - Executive summary (2-3 sentences)
        - Key findings organized by topic
        - Important statistics and data points
        - Expert quotes or insights (if available)
        - Current trends and future predictions
        - Practical applications and examples
        - Source references where applicable
        
        Keep the response concise but comprehensive, focusing on the most valuable information.
        """

        return Task(
            description=description, expected_output=expected_output, agent=agent
        )

    @staticmethod
    def writing_task(agent, config: Dict) -> Task:
        """Task for writing the main article content"""

        description = f"""
        Write a professional {config.get("article_type", "blog post")} on "{config.get("topic", "")}"
        
        Specifications:
        - Target audience: {config.get("target_audience", "general readers")}
        - Tone: {config.get("tone", "professional")}
        - Target length: {config.get("max_words", 1500)} words
        - Keywords: {", ".join(config.get("keywords", []))}
        
        Requirements:
        1. Create an SEO-optimized title (50-60 characters)
        2. Write an engaging introduction (150-200 words)
        3. Structure with clear headings (H2, H3)
        4. Include the research findings naturally
        5. Integrate keywords naturally (1-3% density)
        6. Provide actionable insights and value
        7. Write a strong conclusion with key takeaways
        8. Maintain readability and professional tone
        
        Use the research data from the previous task to inform your writing.
        Make the content engaging, informative, and valuable to readers.
        """

        expected_output = f"""
        A complete article with:
        
        TITLE: [SEO-optimized title]
        
        INTRODUCTION:
        [Engaging introduction that hooks readers]
        
        MAIN CONTENT:
        [Well-structured content with H2/H3 headings, {config.get("max_words", 1500)} words]
        
        CONCLUSION:
        [Strong conclusion with key takeaways]
        
        The article should be publication-ready and optimized for both readers and search engines.
        """

        return Task(
            description=description, expected_output=expected_output, agent=agent
        )

    @staticmethod
    def seo_optimization_task(agent, config: Dict) -> Task:
        """Task for SEO optimization and analysis"""

        description = f"""
        Analyze and optimize the article for SEO performance.
        
        Target keywords: {", ".join(config.get("keywords", []))}
        Focus level: {config.get("seo_focus", "medium")}
        
        Perform:
        1. Keyword density analysis
        2. Content structure evaluation
        3. SEO score calculation (1-100)
        4. Specific improvement recommendations
        5. Meta description creation (150-160 chars)
        6. Readability assessment
        
        Provide actionable SEO recommendations to improve search ranking.
        """

        expected_output = """
        SEO Analysis Report:
        
        SEO SCORE: [X/100]
        
        KEYWORD ANALYSIS:
        - Primary keyword density and placement
        - Keyword distribution assessment
        
        RECOMMENDATIONS:
        [Specific, actionable SEO improvements]
        
        META DESCRIPTION:
        [150-160 character meta description]
        
        READABILITY SCORE:
        [Assessment with improvement suggestions]
        """

        return Task(
            description=description, expected_output=expected_output, agent=agent
        )

    @staticmethod
    def editing_task(agent, config: Dict) -> Task:
        """Task for editing and finalizing the article"""

        description = f"""
        Review and edit the article to ensure publication quality.
        
        Focus on:
        1. Grammar, spelling, and punctuation
        2. Content flow and structure
        3. Tone consistency for {config.get("target_audience", "general readers")}
        4. SEO optimization implementation
        5. Fact-checking and accuracy
        6. Readability improvements
        
        Apply SEO recommendations while maintaining natural readability.
        Ensure the article provides genuine value to readers.
        """

        expected_output = """
        FINAL ARTICLE:
        [Complete, polished article ready for publication]
        
        EDITING SUMMARY:
        - Key improvements made
        - SEO optimizations applied
        - Quality assurance notes
        
        FINAL METRICS:
        - Word count
        - Readability level
        - SEO score
        """

        return Task(
            description=description, expected_output=expected_output, agent=agent
        )


# Fixed article_generator.py (key improvements)
import os
from typing import Dict, List, Optional, Any
from crewai import Crew, Process
import logging
from datetime import datetime
import time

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

        # Initialize web scraper
        if config.get("search_method") == "serper":
            if not os.getenv("SERPER_API_KEY"):
                logger.warning(
                    "Serper API key not found, falling back to BeautifulSoup"
                )
                self.web_scraper = BeautifulSoupScraper()
            else:
                self.web_scraper = SerperScraper()
        else:
            self.web_scraper = BeautifulSoupScraper()

        # Validate API keys
        self._validate_api_keys()

    def _validate_api_keys(self):
        """Validate required API keys are present"""
        required_keys = ["OPENAI_API_KEY"]
        missing_keys = []

        for key in required_keys:
            if not os.getenv(key):
                missing_keys.append(key)

        if missing_keys:
            raise ValueError(f"Missing required API keys: {', '.join(missing_keys)}")

    def generate_article(self) -> Dict[str, Any]:
        """Generate a complete article with SEO optimization"""
        try:
            logger.info(
                f"Starting article generation for topic: {self.config.get('topic')}"
            )

            # Step 1: Research the topic
            research_data = self._conduct_research()

            # Step 2: Run CrewAI workflow with better error handling
            crew_result = self._run_crew_workflow_robust(research_data)

            # Step 3: Perform SEO analysis
            seo_analysis = self._perform_seo_analysis(crew_result)

            # Step 4: Generate additional content
            additional_content = self._generate_additional_content(crew_result)

            # Step 5: Compile final result
            final_result = self._compile_final_result(
                crew_result, seo_analysis, additional_content, research_data
            )

            logger.info("Article generation completed successfully")
            return final_result

        except Exception as e:
            logger.error(f"Error in article generation: {e}")
            return self._generate_emergency_fallback()

    def _run_crew_workflow_robust(self, research_data: List[Dict]) -> Dict:
        """Run CrewAI workflow with robust error handling"""
        max_retries = 2

        for attempt in range(max_retries):
            try:
                logger.info(
                    f"Attempting CrewAI workflow (attempt {attempt + 1}/{max_retries})"
                )

                # Initialize agents
                research_agent = self.agents.research_agent()
                writer_agent = self.agents.content_writer_agent()
                seo_agent = self.agents.seo_specialist_agent()
                editor_agent = self.agents.editor_agent()

                # Create tasks with simplified requirements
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
                    config=self.config,
                )

                editing_task = ArticleTasks.editing_task(
                    agent=editor_agent,
                    config=self.config,
                )

                # Create crew with error handling
                crew = Crew(
                    agents=[research_agent, writer_agent, seo_agent, editor_agent],
                    tasks=[research_task, writing_task, seo_task, editing_task],
                    process=Process.sequential,
                    verbose=True,
                    memory=False,  # Disable memory to avoid conflicts
                    max_execution_time=1200,  # 20 minutes max
                )

                # Execute with timeout
                result = crew.kickoff()

                if result:
                    logger.info("CrewAI workflow completed successfully")
                    return {"crew_output": str(result), "method": "crewai"}

            except Exception as e:
                logger.error(f"CrewAI attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    time.sleep(5)  # Wait before retry
                    continue
                else:
                    logger.warning("All CrewAI attempts failed, using fallback")

        # Use enhanced fallback
        return self._enhanced_fallback_generation(research_data)

    def _enhanced_fallback_generation(self, research_data: List[Dict]) -> Dict:
        """Enhanced fallback generation with better content quality"""
        try:
            logger.info("Using enhanced fallback generation...")

            topic = self.config.get("topic", "")
            keywords = self.config.get("keywords", [])
            word_count = self.config.get("max_words", 1500)
            tone = self.config.get("tone", "professional")
            audience = self.config.get("target_audience", "general readers")

            # Create a more sophisticated article
            title = f"{topic}: Complete Guide for {audience.title()}"

            # Build research summary
            research_insights = ""
            if research_data:
                research_insights = "\n\nBased on recent industry research:\n"
                for i, data in enumerate(research_data[:3], 1):
                    research_insights += f"• {data.get('title', 'Industry source')} highlights key developments in {topic.lower()}\n"

            article = f"""# {title}

## Introduction

{topic} represents a transformative force in today's rapidly evolving landscape. For {audience}, understanding the implications and opportunities within {topic} is crucial for staying competitive and informed. This comprehensive guide explores the latest developments, practical applications, and future trends that are shaping the industry.

{research_insights}

## Current Landscape and Trends

The {topic.lower()} sector has experienced unprecedented growth and innovation. Key trends include:

### Technology Integration
Modern approaches to {topic.lower()} leverage cutting-edge technologies to enhance efficiency and outcomes. Organizations are increasingly adopting sophisticated solutions that address traditional challenges while opening new opportunities.

### Market Dynamics
The market for {topic.lower()} solutions continues to expand, driven by increasing demand from {audience} and technological advancement. Industry leaders are investing heavily in research and development to maintain competitive advantages.

### Best Practices and Implementation
Successful implementation of {topic.lower()} strategies requires careful planning and execution. Leading organizations focus on:

- Strategic planning and goal alignment
- Technology selection and integration
- Team training and development
- Performance monitoring and optimization
- Continuous improvement processes

## Practical Applications

{topic} offers numerous practical applications across various scenarios:

### For Professionals
Professionals working with {topic.lower()} can benefit from understanding core principles and emerging methodologies. Key areas of focus include skill development, technology adoption, and strategic implementation.

### Industry Applications
Various industries are leveraging {topic.lower()} to improve operations, enhance customer experiences, and drive innovation. Success stories demonstrate the transformative potential of well-executed strategies.

## Challenges and Solutions

While {topic.lower()} presents significant opportunities, it also comes with challenges:

### Common Obstacles
- Implementation complexity
- Resource requirements
- Technical limitations
- Change management

### Proven Solutions
- Phased implementation approaches
- Comprehensive training programs
- Technology partnerships
- Regular progress evaluation

## Future Outlook

The future of {topic.lower()} looks promising, with continued innovation expected across multiple dimensions. Emerging trends suggest that organizations investing in {topic.lower()} capabilities today will be well-positioned for future success.

Key areas to watch include technological advancement, regulatory developments, and market evolution. Staying informed about these trends will be crucial for {audience} looking to maximize their investment in {topic.lower()} initiatives.

## Key Takeaways

Understanding {topic} is essential for {audience} in today's competitive environment. By focusing on strategic implementation, continuous learning, and practical application, organizations can realize significant benefits from their {topic.lower()} investments.

The integration of {", ".join(keywords)} represents a strategic opportunity that should not be overlooked. Success requires commitment, proper planning, and ongoing adaptation to changing market conditions.

---

*This article provides foundational knowledge about {topic} for {audience}. For the latest updates and detailed implementation guidance, continue following industry developments and expert recommendations.*
"""

            return {
                "crew_output": article,
                "method": "enhanced_fallback",
                "research_data_used": len(research_data),
                "content_quality": "enhanced",
            }

        except Exception as e:
            logger.error(f"Enhanced fallback generation failed: {e}")
            return self._generate_emergency_fallback()

    def _generate_emergency_fallback(self) -> Dict:
        """Emergency fallback for when all else fails"""
        topic = self.config.get("topic", "Topic")

        basic_article = f"""# {topic}: Essential Guide

## Introduction
{topic} is an important subject that requires careful consideration and understanding.

## Key Points
Understanding {topic} involves several important aspects that professionals should consider.

## Conclusion
{topic} represents significant opportunities for those who take the time to understand its implications.

This content was generated as a basic fallback due to technical limitations.
"""

        return {
            "crew_output": basic_article,
            "method": "emergency_fallback",
            "error": "Primary generation methods failed",
        }

    def _conduct_research(self) -> List[Dict]:
        """Conduct research with better error handling"""
        try:
            logger.info("Conducting research...")
            topic = self.config.get("topic", "")
            keywords = self.config.get("keywords", [])

            research_data = self.web_scraper.research_topic(
                topic=topic,
                keywords=keywords,
                num_sources=3,  # Reduced to avoid rate limiting
            )

            logger.info(f"Research completed with {len(research_data)} sources")
            return research_data

        except Exception as e:
            logger.error(f"Research failed: {e}")
            return []

    def _perform_seo_analysis(self, crew_result: Dict) -> Dict:
        """Perform SEO analysis with error handling"""
        try:
            article_content = self._extract_article_content(crew_result)
            title = self._extract_title(crew_result)

            if not article_content:
                return {"seo_score": 0, "error": "No content to analyze"}

            seo_analysis = self.seo_optimizer.analyze_content(
                content=article_content,
                title=title,
                keywords=self.config.get("keywords", []),
                meta_description="",
            )

            return seo_analysis

        except Exception as e:
            logger.error(f"SEO analysis failed: {e}")
            return {"seo_score": 0, "error": str(e)}

    def _extract_article_content(self, crew_result: Dict) -> str:
        """Extract article content from crew result"""
        return crew_result.get("crew_output", "")

    def _extract_title(self, crew_result: Dict) -> str:
        """Extract title from crew result"""
        content = self._extract_article_content(crew_result)
        lines = content.split("\n")

        for line in lines:
            if line.startswith("# "):
                return line.replace("# ", "").strip()

        return self.config.get("topic", "Article Title")

    def _generate_additional_content(self, crew_result: Dict) -> Dict:
        """Generate additional content"""
        try:
            article_content = self._extract_article_content(crew_result)

            return {
                "meta_description": self._generate_meta_description(article_content),
                "image_suggestions": self._generate_image_suggestions(),
                "social_content": self._generate_social_content(),
            }
        except Exception as e:
            logger.error(f"Additional content generation failed: {e}")
            return {}

    def _generate_meta_description(self, content: str) -> str:
        """Generate meta description"""
        topic = self.config.get("topic", "")
        keywords = self.config.get("keywords", [])

        # Simple meta description generation
        meta = f"Comprehensive guide to {topic}"
        if keywords:
            meta += f" covering {keywords[0]}"
        meta += ". Expert insights and practical advice."

        return meta[:160]

    def _generate_image_suggestions(self) -> List[str]:
        """Generate image suggestions"""
        topic = self.config.get("topic", "")
        return [
            f"Professional illustration of {topic}",
            f"Infographic showing {topic} statistics",
            f"Modern design featuring {topic} concepts",
        ]

    def _generate_social_content(self) -> Dict:
        """Generate social media content"""
        topic = self.config.get("topic", "")
        return {
            "linkedin": f"New comprehensive guide to {topic} - essential reading for professionals",
            "twitter": f"Everything you need to know about {topic} in one place 📊",
            "facebook": f"Check out our latest article on {topic} - packed with insights!",
        }

    def _compile_final_result(
        self,
        crew_result: Dict,
        seo_analysis: Dict,
        additional_content: Dict,
        research_data: List[Dict],
    ) -> Dict:
        """Compile final result"""
        article_content = self._extract_article_content(crew_result)
        title = self._extract_title(crew_result)

        return {
            "title": title,
            "article": article_content,
            "meta_description": additional_content.get("meta_description", ""),
            "image_suggestions": additional_content.get("image_suggestions", []),
            "social_content": additional_content.get("social_content", {}),
            "seo_analysis": seo_analysis,
            "seo_score": seo_analysis.get("seo_score", 0),
            "readability": seo_analysis.get("readability", {}).get("level", "Standard"),
            "keywords_used": self._count_keywords_used(article_content),
            "word_count": len(article_content.split()) if article_content else 0,
            "research_data": research_data,
            "generation_method": crew_result.get("method", "unknown"),
            "generation_config": self.config,
            "timestamp": datetime.now().isoformat(),
            "status": "success",
        }

    def _count_keywords_used(self, content: str) -> List[str]:
        """Count which keywords were used"""
        keywords_used = []
        content_lower = content.lower()

        for keyword in self.config.get("keywords", []):
            if keyword.lower() in content_lower:
                keywords_used.append(keyword)

        return keywords_used
