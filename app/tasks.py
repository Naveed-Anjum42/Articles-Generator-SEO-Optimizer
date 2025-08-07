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
            for i, data in enumerate(research_data, 1):
                research_context += f"\n{i}. Source: {data.get('title', 'Unknown')}\n"
                research_context += f"   URL: {data.get('url', 'N/A')}\n"
                research_context += f"   Content: {data.get('content', '')[:500]}...\n"

        description = f"""
        Conduct comprehensive research on the topic: "{topic}"
        
        Target Keywords: {", ".join(keywords)}
        
        Your research should include:
        1. Current trends and latest developments (2024-2025)
        2. Key statistics and data points
        3. Expert opinions and industry insights
        4. Case studies and real-world examples
        5. Emerging technologies or methodologies
        6. Market analysis and future predictions
        7. Common challenges and solutions
        8. Best practices and recommendations
        
        {research_context}
        
        Focus on gathering information that will help create a comprehensive, 
        up-to-date article that provides genuine value to readers. Ensure all 
        information is current, accurate, and from credible sources.
        
        Output your research in a structured format with clear sections and 
        source attribution where possible.
        """

        expected_output = """
        A comprehensive research report including:
        - Executive summary of key findings
        - Current trends and developments
        - Important statistics and data points
        - Expert insights and quotes
        - Case studies and examples
        - Future outlook and predictions
        - Key challenges and opportunities
        - Recommended further reading sources
        
        Format the output in clear sections with proper citations.
        """

        return Task(
            description=description, expected_output=expected_output, agent=agent
        )

    @staticmethod
    def writing_task(agent, config: Dict, research_output: str = "") -> Task:
        """Task for writing the main article content"""

        description = f"""
        Write a comprehensive, engaging article based on the research provided and the following specifications:
        
        Topic: {config.get("topic", "")}
        Target Keywords: {", ".join(config.get("keywords", []))}
        Writing Tone: {config.get("tone", "professional")}
        Target Audience: {config.get("target_audience", "general readers")}
        Article Type: {config.get("article_type", "blog post")}
        Target Word Count: {config.get("max_words", 1500)} words
        SEO Focus Level: {config.get("seo_focus", "medium")}
        
        Research Data to Use:
        {research_output}
        
        Article Requirements:
        1. Create a compelling, SEO-optimized title (50-60 characters)
        2. Write an engaging introduction that hooks the reader
        3. Structure content with clear headings and subheadings (H2, H3)
        4. Naturally integrate target keywords throughout the content
        5. Include specific examples, statistics, and actionable insights
        6. Write in a {config.get("tone", "professional")} tone suitable for {config.get("target_audience", "general readers")}
        7. Ensure content provides genuine value and answers reader questions
        8. Include a strong conclusion with key takeaways
        9. Maintain readability with appropriate paragraph length and sentence structure
        10. Follow best practices for {config.get("article_type", "blog post")} format
        
        SEO Guidelines:
        - Primary keyword density: 1-3%
        - Include keywords in title, headings, and naturally throughout content
        - Use semantic keywords and related terms
        - Optimize for featured snippets where appropriate
        - Include internal linking opportunities (mention as [INTERNAL LINK] suggestions)
        
        Content Structure:
        1. Title
        2. Introduction (150-200 words)
        3. Main content with 3-5 major sections
        4. Conclusion (100-150 words)
        
        Write original, high-quality content that will rank well in search engines 
        while providing exceptional value to readers.
        """

        expected_output = f"""
        A complete article including:
        
        TITLE: [SEO-optimized title 50-60 characters]
        
        INTRODUCTION:
        [Engaging 150-200 word introduction]
        
        MAIN CONTENT:
        [Well-structured content with H2/H3 headings, approximately {config.get("max_words", 1500)} words total]
        
        CONCLUSION:
        [Strong conclusion with key takeaways, 100-150 words]
        
        INTERNAL LINKING SUGGESTIONS:
        [List of suggested internal links and anchor text]
        
        The article should be publication-ready, engaging, and optimized for both 
        search engines and human readers.
        """

        return Task(
            description=description, expected_output=expected_output, agent=agent
        )

    @staticmethod
    def seo_optimization_task(agent, article_content: str, config: Dict) -> Task:
        """Task for SEO optimization and analysis"""

        description = f"""
        Perform comprehensive SEO optimization and analysis on the provided article content.
        
        Target Keywords: {", ".join(config.get("keywords", []))}
        SEO Focus Level: {config.get("seo_focus", "medium")}
        Target Word Count: {config.get("max_words", 1500)}
        
        Article Content to Analyze:
        {article_content}
        
        SEO Analysis Required:
        1. Keyword density analysis for all target keywords
        2. Keyword placement optimization (title, headings, content)
        3. Content structure evaluation (headings, paragraphs, lists)
        4. Readability assessment
        5. Meta description suggestions
        6. Internal linking opportunities
        7. Featured snippet optimization suggestions
        8. Semantic keyword recommendations
        9. Overall SEO score calculation
        10. Specific improvement recommendations
        
        Optimization Guidelines:
        - Primary keyword: 1-3% density
        - Secondary keywords: 0.5-2% density
        - Keywords should appear in title, H2/H3 headings, and naturally in content
        - Maintain natural readability
        - Optimize for user intent and search intent
        - Ensure content answers common questions
        
        Provide specific, actionable recommendations for improvement.
        """

        expected_output = """
        Comprehensive SEO Analysis Report:
        
        KEYWORD ANALYSIS:
        - Primary keyword density and placement
        - Secondary keyword optimization
        - Keyword distribution throughout content
        
        CONTENT STRUCTURE ANALYSIS:
        - Heading optimization
        - Content flow and organization
        - Readability metrics
        
        SEO SCORE: [X/100]
        
        META CONTENT SUGGESTIONS:
        - Optimized meta description (150-160 characters)
        - Meta title suggestions
        - Focus keyphrases
        
        IMPROVEMENT RECOMMENDATIONS:
        [Specific, prioritized list of SEO improvements]
        
        SEMANTIC KEYWORDS:
        [List of related keywords to naturally include]
        
        FEATURED SNIPPET OPPORTUNITIES:
        [Suggestions for optimizing for featured snippets]
        """

        return Task(
            description=description, expected_output=expected_output, agent=agent
        )

    @staticmethod
    def editing_task(
        agent, article_content: str, seo_analysis: str, config: Dict
    ) -> Task:
        """Task for editing and refining the article"""

        description = f"""
        Review and edit the article content to ensure it meets the highest quality standards.
        
        Original Article:
        {article_content}
        
        SEO Analysis and Recommendations:
        {seo_analysis}
        
        Target Specifications:
        - Topic: {config.get("topic", "")}
        - Tone: {config.get("tone", "professional")}
        - Target Audience: {config.get("target_audience", "")}
        - Word Count Target: {config.get("max_words", 1500)}
        
        Editing Focus Areas:
        1. Content accuracy and factual verification
        2. Grammar, spelling, and punctuation
        3. Tone consistency and appropriateness for target audience
        4. Flow, transitions, and logical structure
        5. Clarity and readability improvements
        6. Implementation of SEO recommendations
        7. Keyword integration optimization
        8. Paragraph and sentence structure refinement
        9. Elimination of redundancy and filler content
        10. Enhancement of value proposition and key messages
        
        Editorial Guidelines:
        - Maintain the original voice while improving clarity
        - Ensure all claims are supported by evidence
        - Improve readability without sacrificing depth
        - Optimize keyword placement naturally
        - Enhance engagement and reader value
        - Ensure publication-ready quality
        
        Apply the SEO recommendations while maintaining natural readability and user value.
        """

        expected_output = """
        FINAL EDITED ARTICLE:
        
        TITLE: [Final optimized title]
        
        ARTICLE CONTENT:
        [Complete edited article with all improvements implemented]
        
        EDITING SUMMARY:
        - Key changes made
        - SEO improvements implemented
        - Readability enhancements
        - Content accuracy verifications
        
        FINAL STATISTICS:
        - Word count
        - Readability score
        - Keyword integration summary
        - Quality score assessment
        
        The final article should be publication-ready and optimized for both 
        search engines and user engagement.
        """

        return Task(
            description=description, expected_output=expected_output, agent=agent
        )

    @staticmethod
    def meta_content_task(agent, final_article: str, config: Dict) -> Task:
        """Task for creating meta content and social media adaptations"""

        description = f"""
        Create comprehensive meta content and social media adaptations for the article.
        
        Final Article Content:
        {final_article}
        
        Target Keywords: {", ".join(config.get("keywords", []))}
        Target Audience: {config.get("target_audience", "")}
        
        Required Meta Content:
        1. SEO-optimized meta description (150-160 characters)
        2. Alternative meta descriptions for A/B testing
        3. Social media post variations for different platforms
        4. Hashtag suggestions
        5. Email subject line variations
        6. LinkedIn post adaptation
        7. Twitter thread outline
        8. Facebook post version
        9. Instagram caption with hashtags
        10. Pinterest description
        
        Guidelines:
        - Include primary keywords naturally
        - Create compelling, click-worthy copy
        - Maintain brand voice and tone
        - Optimize for each platform's best practices
        - Include clear value propositions
        - Add appropriate calls-to-action
        
        Ensure all meta content accurately represents the article while maximizing click-through potential.
        """

        expected_output = """
        COMPLETE META CONTENT PACKAGE:
        
        META DESCRIPTIONS:
        - Primary (150-160 chars): [SEO-optimized description]
        - Alternative 1: [A/B test variation]
        - Alternative 2: [A/B test variation]
        
        SOCIAL MEDIA CONTENT:
        
        LinkedIn Post:
        [Professional post with industry insights]
        
        Twitter/X Thread:
        [5-7 tweet thread outline with key points]
        
        Facebook Post:
        [Engaging post with visual suggestions]
        
        Instagram Caption:
        [Visual-focused caption with hashtags]
        
        Pinterest Description:
        [SEO-optimized description for Pinterest]
        
        EMAIL MARKETING:
        - Subject Line 1: [Compelling subject]
        - Subject Line 2: [Alternative version]
        - Preview Text: [Email preview optimization]
        
        HASHTAG SUGGESTIONS:
        - Primary hashtags: [5-10 main hashtags]
        - Platform-specific hashtags for each social media platform
        
        All content should be ready for immediate use across marketing channels.
        """

        return Task(
            description=description, expected_output=expected_output, agent=agent
        )

    @staticmethod
    def image_suggestions_task(agent, final_article: str, config: Dict) -> Task:
        """Task for suggesting images and visual content"""

        description = f"""
        Analyze the article content and provide comprehensive visual content suggestions.
        
        Article Content:
        {final_article}
        
        Topic: {config.get("topic", "")}
        Target Audience: {config.get("target_audience", "")}
        
        Visual Content Requirements:
        1. Featured image suggestions with detailed descriptions
        2. In-content image suggestions for each major section
        3. Infographic concepts and data visualization ideas
        4. Social media image suggestions
        5. Alt text recommendations for SEO
        6. Image optimization guidelines
        7. Visual content themes and styles
        8. Stock photo search keywords
        9. Custom graphic suggestions
        10. Video content ideas (if applicable)
        
        Consider:
        - Brand alignment and visual consistency
        - Target audience preferences
        - Platform-specific requirements
        - SEO optimization through alt text
        - Engagement optimization
        - Accessibility requirements
        - Mobile optimization
        
        Provide specific, actionable visual content recommendations.
        """

        expected_output = """
        COMPREHENSIVE VISUAL CONTENT GUIDE:
        
        FEATURED IMAGE SUGGESTIONS:
        1. [Detailed description with composition, colors, mood]
        2. [Alternative concept with rationale]
        3. [Third option with target audience focus]
        
        IN-CONTENT IMAGES:
        - Section 1: [Specific image suggestion with alt text]
        - Section 2: [Image concept with SEO keywords]
        - Section 3: [Visual element suggestion]
        [Continue for all major sections]
        
        INFOGRAPHIC CONCEPTS:
        - [Data visualization idea 1]
        - [Process diagram suggestion]
        - [Comparison chart concept]
        
        SOCIAL MEDIA VISUALS:
        - Instagram: [Visual concept and specifications]
        - LinkedIn: [Professional visual suggestion]
        - Twitter: [Engaging visual for shares]
        - Facebook: [Eye-catching visual concept]
        
        ALT TEXT SUGGESTIONS:
        [SEO-optimized alt text for each suggested image]
        
        STOCK PHOTO KEYWORDS:
        [List of effective search terms for finding relevant stock photos]
        
        VISUAL STYLE GUIDELINES:
        - Color palette suggestions
        - Typography recommendations
        - Visual mood and tone
        - Brand consistency notes
        
        All suggestions should enhance article engagement and SEO performance.
        """

        return Task(
            description=description, expected_output=expected_output, agent=agent
        )

    @staticmethod
    def fact_checking_task(
        agent, article_content: str, research_data: List[Dict] = None
    ) -> Task:
        """Task for fact-checking and verification"""

        description = f"""
        Conduct thorough fact-checking and verification of the article content.
        
        Article Content to Verify:
        {article_content}
        
        Available Research Sources:
        {research_data if research_data else "No additional research data provided"}
        
        Fact-Checking Requirements:
        1. Verify all statistical claims and data points
        2. Check the accuracy of quotes and attributions
        3. Validate technical information and terminology
        4. Confirm current relevance of information (2024-2025)
        5. Cross-reference claims with authoritative sources
        6. Identify any potential misinformation or outdated data
        7. Verify company information, dates, and events
        8. Check for logical consistency throughout the article
        9. Validate any regulatory or legal information
        10. Ensure proper context for all claims
        
        Focus Areas:
        - Statistical accuracy and source credibility
        - Currency of information (recent data preferred)
        - Authority of sources cited
        - Potential bias or misleading statements
        - Technical accuracy for specialized topics
        - Compliance with industry standards
        
        Provide specific recommendations for any corrections needed.
        """

        expected_output = """
        FACT-CHECKING REPORT:
        
        VERIFICATION STATUS: [VERIFIED/NEEDS REVISION/REQUIRES SOURCES]
        
        VERIFIED FACTS:
        [List of confirmed accurate information]
        
        FLAGGED ITEMS:
        [Items requiring correction or additional verification]
        
        RECOMMENDED CORRECTIONS:
        - [Specific correction 1 with reasoning]
        - [Specific correction 2 with source]
        - [Additional corrections as needed]
        
        SOURCE RECOMMENDATIONS:
        [Suggestions for additional authoritative sources]
        
        OUTDATED INFORMATION:
        [Any information that needs updating]
        
        ACCURACY SCORE: [X/100]
        
        CREDIBILITY ASSESSMENT:
        [Overall assessment of article credibility and trustworthiness]
        
        FINAL RECOMMENDATIONS:
        [Priority actions for improving factual accuracy]
        """

        return Task(
            description=description, expected_output=expected_output, agent=agent
        )


# Utility functions for task management
def create_custom_task(description: str, expected_output: str, agent) -> Task:
    """Create a custom task with specified parameters"""
    return Task(description=description, expected_output=expected_output, agent=agent)


def get_task_dependencies() -> Dict[str, List[str]]:
    """Return task dependencies mapping"""
    return {
        "research": [],
        "writing": ["research"],
        "seo_optimization": ["writing"],
        "editing": ["writing", "seo_optimization"],
        "meta_content": ["editing"],
        "image_suggestions": ["editing"],
        "fact_checking": ["research", "writing"],
    }


def validate_task_sequence(task_sequence: List[str]) -> bool:
    """Validate that task sequence respects dependencies"""
    dependencies = get_task_dependencies()
    completed_tasks = set()

    for task in task_sequence:
        required_deps = dependencies.get(task, [])
        if not all(dep in completed_tasks for dep in required_deps):
            return False
        completed_tasks.add(task)

    return True
