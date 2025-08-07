class Config:
    """Configuration settings for the Article Generator"""

    # API Settings
    OPENAI_MODEL = "gpt-4"
    GEMINI_MODEL = "gemini-2.5-flash"

    # CrewAI Settings
    CREW_VERBOSE = True
    CREW_MEMORY = True

    # Web Scraping Settings
    BEAUTIFULSOUP_HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    REQUEST_TIMEOUT = 10
    MAX_RETRIES = 3

    # Serper API Settings
    SERPER_BASE_URL = "https://google.serper.dev/search"
    SERPER_SEARCH_RESULTS = 10

    # SEO Settings
    TARGET_KEYWORD_DENSITY = {
        "primary": (1.0, 3.0),  # 1-3% for primary keywords
        "secondary": (0.5, 2.0),  # 0.5-2% for secondary keywords
    }

    MIN_WORD_COUNT = 300
    MAX_WORD_COUNT = 5000

    # Article Structure
    ARTICLE_SECTIONS = ["introduction", "main_content", "conclusion"]

    # Image Search Keywords
    IMAGE_KEYWORDS = ["high quality", "professional", "stock photo", "illustration"]

    # Common Stop Words for SEO Analysis
    STOP_WORDS = {
        "the",
        "a",
        "an",
        "and",
        "or",
        "but",
        "in",
        "on",
        "at",
        "to",
        "for",
        "of",
        "with",
        "by",
        "from",
        "up",
        "about",
        "into",
        "through",
        "during",
        "before",
        "after",
        "above",
        "below",
        "between",
        "among",
        "is",
        "are",
        "was",
        "were",
        "be",
        "been",
        "being",
        "have",
        "has",
        "had",
        "do",
        "does",
        "did",
        "will",
        "would",
        "could",
        "should",
        "may",
        "might",
        "must",
        "can",
        "this",
        "that",
        "these",
        "those",
        "i",
        "you",
        "he",
        "she",
        "it",
        "we",
        "they",
        "me",
        "him",
        "her",
        "us",
        "them",
        "my",
        "your",
        "his",
        "her",
        "its",
        "our",
        "their",
    }

    # SEO Recommendations Templates
    SEO_RECOMMENDATIONS = {
        "keyword_density_low": "Consider increasing keyword density for better SEO optimization",
        "keyword_density_high": "Keyword density is too high, consider reducing to avoid keyword stuffing",
        "title_length": "Title should be between 50-60 characters for optimal SEO",
        "meta_description_length": "Meta description should be between 150-160 characters",
        "headings_needed": "Consider adding more headings (H2, H3) to improve content structure",
        "internal_links": "Add internal links to improve site navigation and SEO",
        "external_links": "Include relevant external links to authoritative sources",
    }

    # Prompt Templates
    RESEARCH_PROMPT = """
    You are a professional researcher. Research the following topic thoroughly and provide:
    1. Current trends and latest information
    2. Key statistics and data points
    3. Expert opinions and insights
    4. Relevant case studies or examples
    
    Topic: {topic}
    Keywords to focus on: {keywords}
    
    Provide comprehensive research data that can be used for article writing.
    """

    WRITING_PROMPT = """
    You are a professional content writer. Write a comprehensive, engaging article based on the research provided.
    
    Requirements:
    - Topic: {topic}
    - Target Keywords: {keywords}
    - Writing Tone: {tone}
    - Target Audience: {audience}
    - Article Type: {article_type}
    - Word Count: Approximately {word_count} words
    - SEO Focus: {seo_focus}
    
    Article Structure:
    1. Compelling title (50-60 characters)
    2. Engaging introduction
    3. Well-structured main content with subheadings
    4. Strong conclusion
    5. Natural keyword integration
    
    Research Data: {research_data}
    
    Write a high-quality, original article that provides value to readers while being optimized for search engines.
    """

    SEO_ANALYSIS_PROMPT = """
    You are an SEO expert. Analyze the following article for SEO optimization:
    
    Article Title: {title}
    Article Content: {content}
    Target Keywords: {keywords}
    
    Provide:
    1. Keyword density analysis
    2. SEO score (1-100)
    3. Specific recommendations for improvement
    4. Readability assessment
    
    Focus on practical, actionable SEO recommendations.
    """

    # Error Messages
    ERROR_MESSAGES = {
        "api_key_missing": "API key is required for this operation",
        "invalid_topic": "Please provide a valid topic for article generation",
        "research_failed": "Failed to gather research data. Please try again.",
        "generation_failed": "Article generation failed. Please check your inputs and try again.",
        "seo_analysis_failed": "SEO analysis could not be completed",
    }

    # Success Messages
    SUCCESS_MESSAGES = {
        "research_complete": "Research data gathered successfully",
        "article_generated": "Article generated successfully",
        "seo_analyzed": "SEO analysis completed",
    }
