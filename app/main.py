# Improved main.py
import streamlit as st
import os
from datetime import datetime
import json
import traceback
from article_generator import ArticleGenerator
from config import Config
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def validate_api_keys(openai_key: str, gemini_key: str = None) -> tuple:
    """Validate API keys and return validation results"""
    issues = []

    if not openai_key or len(openai_key) < 20:
        issues.append("OpenAI API key appears invalid")

    if gemini_key and len(gemini_key) < 20:
        issues.append("Gemini API key appears invalid")

    return len(issues) == 0, issues


def create_enhanced_config(
    topic,
    keywords,
    tone,
    audience,
    article_type,
    max_words,
    seo_focus,
    search_method,
):
    """Create enhanced configuration with better defaults"""
    return {
        "topic": topic.strip(),
        "keywords": [k.strip() for k in keywords if k.strip()],
        "tone": tone.lower(),
        "target_audience": audience,
        "article_type": article_type.lower().replace(" ", "_"),
        "max_words": max_words,
        "seo_focus": seo_focus.lower(),
        "search_method": "serper" if "Serper" in search_method else "beautifulsoup",
        "generation_timeout": 1200,  # 20 minutes
        "retry_attempts": 2,
        "fallback_enabled": True,
    }


def display_generation_progress():
    """Display progress indicators during generation"""
    progress_bar = st.progress(0)
    status_text = st.empty()

    steps = [
        "Initializing AI agents...",
        "Conducting research...",
        "Generating article content...",
        "Optimizing for SEO...",
        "Finalizing article...",
    ]

    for i, step in enumerate(steps):
        status_text.text(step)
        progress_bar.progress((i + 1) / len(steps))
        if i < len(steps) - 1:  # Don't sleep on the last step
            st.time.sleep(1)

    return progress_bar, status_text


def main():
    st.set_page_config(
        page_title="AI Article Generator & SEO Optimizer",
        page_icon="📝",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.title("AI Article Generator & SEO Optimizer")
    st.markdown("Generate high-quality, SEO-optimized articles using AI agents")

    # Sidebar Configuration
    with st.sidebar:
        st.header("🔑 API Configuration")

        # API Keys with better validation
        openai_api_key = st.text_input(
            "OpenAI API Key",
            type="password",
            help="Required: Enter your OpenAI API key for GPT-4",
            placeholder="sk-...",
        )

        gemini_api_key = st.text_input(
            "Google Gemini API Key (Optional)",
            type="password",
            help="Optional: Enter your Google Gemini API key for enhanced performance",
            placeholder="AI...",
        )

        # Validate API keys
        if openai_api_key:
            is_valid, issues = validate_api_keys(openai_api_key, gemini_api_key)
            if not is_valid:
                for issue in issues:
                    st.warning(issue)

        st.header("🔍 Search Configuration")
        search_method = st.selectbox(
            "Search Method",
            ["BeautifulSoup (Free)", "Serper API (Paid)"],
            help="BeautifulSoup is free but may have limitations. Serper API provides better results but requires a paid API key.",
        )

        serper_api_key = None
        if search_method == "Serper API (Paid)":
            serper_api_key = st.text_input(
                "Serper API Key",
                type="password",
                help="Required for Serper API method",
                placeholder="your-serper-key",
            )

        st.header("⚙️ Generation Settings")
        max_words = st.slider("Target Word Count", 500, 3000, 1500, step=100)
        seo_focus = st.selectbox(
            "SEO Optimization Level", ["High", "Medium", "Low"], index=0
        )

    # Main Content Area
    col1, col2 = st.columns([2, 1])

    with col1:
        st.header("Article Generation")

        with st.form("article_generation_form", clear_on_submit=False):
            # Topic Input
            topic = st.text_input(
                "Article Topic *",
                placeholder="e.g., Artificial Intelligence in Healthcare 2025",
                help="Enter a specific, focused topic for your article",
            )

            # Keywords Input
            keywords_input = st.text_area(
                "Target Keywords (one per line)",
                placeholder="artificial intelligence\nhealthcare technology\nmedical AI\npatient care",
                height=100,
                help="Enter 3-5 relevant keywords, one per line",
            )

            # Article Configuration
            col1_form, col2_form = st.columns(2)

            with col1_form:
                tone = st.selectbox(
                    "Writing Tone",
                    ["Professional", "Conversational", "Academic", "Technical"],
                    help="Choose the tone that matches your target audience",
                )

                target_audience = st.text_input(
                    "Target Audience",
                    placeholder="e.g., Healthcare professionals, Technology enthusiasts",
                    help="Describe your target readers",
                )

            with col2_form:
                article_type = st.selectbox(
                    "Article Type",
                    [
                        "Blog Post",
                        "News Article",
                        "How-to Guide",
                        "Industry Analysis",
                        "Opinion Piece",
                    ],
                    help="Choose the format that best fits your content goals",
                )

            # Generation Button
            submit_button = st.form_submit_button(
                "🚀 Generate Article", type="primary", use_container_width=True
            )

        # Article Generation Process
        if submit_button:
            # Input Validation
            validation_errors = []

            if not topic:
                validation_errors.append("Please enter an article topic")
            if not openai_api_key:
                validation_errors.append("OpenAI API key is required")
            if search_method == "Serper API (Paid)" and not serper_api_key:
                validation_errors.append(
                    "Serper API key is required for the selected search method"
                )

            keywords_list = [k.strip() for k in keywords_input.split("\n") if k.strip()]
            if len(keywords_list) < 1:
                validation_errors.append("Please enter at least one keyword")
            elif len(keywords_list) > 10:
                validation_errors.append("Please limit to maximum 10 keywords")

            # Display validation errors
            if validation_errors:
                for error in validation_errors:
                    st.error(error)
            else:
                # Set environment variables
                os.environ["OPENAI_API_KEY"] = openai_api_key
                if gemini_api_key:
                    os.environ["GEMINI_API_KEY"] = gemini_api_key
                if serper_api_key:
                    os.environ["SERPER_API_KEY"] = serper_api_key

                # Create configuration
                config = create_enhanced_config(
                    topic,
                    keywords_list,
                    tone,
                    target_audience,
                    article_type,
                    max_words,
                    seo_focus,
                    search_method,
                )

                # Generation Process with Progress
                with st.spinner("🔄 Generating your article..."):
                    try:
                        # Initialize generator
                        generator = ArticleGenerator(config)

                        # Display progress
                        progress_container = st.container()
                        with progress_container:
                            st.info(
                                "🔬 Research Phase: Gathering latest information..."
                            )

                        # Generate article
                        result = generator.generate_article()

                        if result and result.get("status") == "success":
                            st.success("✅ Article generated successfully!")

                            # Store results in session state
                            st.session_state["generated_article"] = result
                            st.session_state["generation_config"] = config
                            st.session_state["generation_timestamp"] = datetime.now()

                            # Display generation summary
                            word_count = result.get("word_count", 0)
                            seo_score = result.get("seo_score", 0)

                        else:
                            error_msg = result.get("error", "Unknown error occurred")
                            st.error(f"❌ Generation failed: {error_msg}")

                            # Log detailed error for debugging
                            logger.error(f"Article generation failed: {error_msg}")
                            logger.error(f"Config: {config}")

                    except Exception as e:
                        st.error(f"❌ An unexpected error occurred: {str(e)}")
                        logger.error(
                            f"Unexpected error in article generation: {traceback.format_exc()}"
                        )

                        # Provide troubleshooting guidance
                        with st.expander("🔧 Troubleshooting Tips"):
                            st.markdown("""
                            **Common issues and solutions:**
                            - **API Key Issues**: Verify your API keys are correct and have sufficient credits
                            - **Rate Limiting**: Try again in a few minutes if you're hitting rate limits
                            - **Topic Too Broad**: Try a more specific topic for better results
                            - **Network Issues**: Check your internet connection
                            
                            **If problems persist:**
                            - Try reducing the target word count
                            - Use fewer keywords (3-5 recommended)
                            - Switch to BeautifulSoup search method if using Serper API
                            """)

    with col2:
        st.header("📊 Generation Status")

        if "generated_article" in st.session_state:
            result = st.session_state["generated_article"]
            config = st.session_state.get("generation_config", {})

            # Generation Summary
            st.subheader("📈 Article Metrics")

            # Metrics in columns
            metric_col1, metric_col2 = st.columns(2)

            with metric_col1:
                word_count = result.get("word_count", 0)
                target_words = config.get("max_words", 1500)
                word_delta = word_count - target_words
                st.metric("Word Count", word_count, delta=word_delta)

                readability = result.get("readability", "Unknown")
                st.metric("Readability", readability)

            with metric_col2:
                seo_score = result.get("seo_score", 0)
                st.metric("SEO Score", f"{seo_score}/100")

            # Keywords Analysis
            if "keywords_used" in result and result["keywords_used"]:
                st.subheader("🎯 Keywords Used")
                total_keywords = len(config.get("keywords", []))
                used_keywords = len(result["keywords_used"])

                st.progress(used_keywords / total_keywords if total_keywords > 0 else 0)

                for keyword in result["keywords_used"]:
                    st.write(f"✅ {keyword}")

                # Show unused keywords
                unused = set(config.get("keywords", [])) - set(result["keywords_used"])
                if unused:
                    st.write("**Unused keywords:**")
                    for keyword in unused:
                        st.write(f"⚠️ {keyword}")

            # Research Sources
            if "research_data" in result and result["research_data"]:
                st.subheader("📚 Research Sources")
                st.write(f"Used {len(result['research_data'])} sources")

                with st.expander("View Sources"):
                    for i, source in enumerate(result["research_data"], 1):
                        st.write(f"**{i}.** {source.get('title', 'Unknown')}")
                        if source.get("url"):
                            st.write(f"🔗 {source['url']}")

        else:
            st.info("Generate an article to see metrics and analysis here.")

            # Quick Tips
            with st.expander("💡 Tips for Better Results"):
                st.markdown("""
                **For best results:**
                - Use specific, focused topics
                - Include 3-5 relevant keywords
                - Choose appropriate tone for your audience
                - Set realistic word count targets
                - Ensure your API keys have sufficient credits
                
                **SEO Optimization:**
                - Include your main keyword in the topic
                - Use long-tail keywords for better ranking
                - Choose audience-specific language
                """)

    # Display Generated Article
    if "generated_article" in st.session_state:
        st.header("📄 Generated Article")
        result = st.session_state["generated_article"]

        # Article Tabs
        tab1, tab2, tab3, tab4 = st.tabs(
            [
                "📝 Article Content",
                "🔍 SEO Analysis",
                "📊 Research Data",
                "💾 Export Options",
            ]
        )

        with tab1:
            # Article Title
            if "title" in result and result["title"]:
                st.subheader("📌 Title")
                st.markdown(f"**{result['title']}**")

            # Main Article Content
            if "article" in result and result["article"]:
                st.subheader("📖 Article Content")

                # Add copy button
                if st.button("📋 Copy Article to Clipboard", key="copy_article"):
                    st.write("Article copied! (Note: Manual copy from text area below)")

                # Display article in a text area for easy copying
                st.text_area(
                    "Article Content (click to select all)",
                    value=result["article"],
                    height=400,
                    key="article_display",
                )

            # Social Media Content
            if "social_content" in result and result["social_content"]:
                st.subheader("📱 Social Media Adaptations")
                social = result["social_content"]

                social_col1, social_col2 = st.columns(2)

                with social_col1:
                    if "linkedin" in social:
                        st.write("**LinkedIn:**")
                        st.write(social["linkedin"])

                    if "twitter" in social:
                        st.write("**Twitter/X:**")
                        st.write(social["twitter"])

                with social_col2:
                    if "facebook" in social:
                        st.write("**Facebook:**")
                        st.write(social["facebook"])

        with tab2:
            if "seo_analysis" in result and result["seo_analysis"]:
                st.subheader("🔍 SEO Performance Analysis")
                analysis = result["seo_analysis"]

                # SEO Score Display
                seo_score = analysis.get("seo_score", 0)
                score_color = (
                    "🟢" if seo_score >= 70 else "🟡" if seo_score >= 40 else "🔴"
                )
                st.markdown(f"### {score_color} Overall SEO Score: {seo_score}/100")

                col1, col2 = st.columns(2)

                with col1:
                    st.write("**Keyword Analysis:**")
                    if "keyword_analysis" in analysis:
                        kw_analysis = analysis["keyword_analysis"]
                        if "density" in kw_analysis:
                            for keyword, density in kw_analysis["density"].items():
                                status = "✅" if 1.0 <= density <= 3.0 else "⚠️"
                                st.write(f"{status} {keyword}: {density}%")

                with col2:
                    st.write("**Content Quality:**")
                    if "content_analysis" in analysis:
                        content_analysis = analysis["content_analysis"]
                        word_count = content_analysis.get("word_count", 0)
                        headings = content_analysis.get("heading_count", 0)
                        st.write(f"📝 Words: {word_count}")
                        st.write(f"📋 Headings: {headings}")

                # Recommendations
                if "recommendations" in analysis and analysis["recommendations"]:
                    st.subheader("💡 SEO Recommendations")
                    for i, rec in enumerate(analysis["recommendations"][:10], 1):
                        st.write(f"**{i}.** {rec}")

            else:
                st.info("SEO analysis data not available")

        with tab3:
            if "research_data" in result and result["research_data"]:
                st.subheader("📚 Research Sources Used")

                for i, source in enumerate(result["research_data"], 1):
                    with st.expander(
                        f"Source {i}: {source.get('title', 'Unknown Source')}"
                    ):
                        st.write(f"**URL:** {source.get('url', 'Not available')}")
                        st.write(
                            f"**Word Count:** {source.get('word_count', 'Unknown')}"
                        )

                        content_preview = source.get("content", "")
                        if content_preview:
                            st.write("**Content Preview:**")
                            st.write(
                                content_preview[:500] + "..."
                                if len(content_preview) > 500
                                else content_preview
                            )
            else:
                st.info("No research data available")

        with tab4:
            st.subheader("💾 Export Your Article")

            # Export Options
            export_col1, export_col2 = st.columns(2)

            with export_col1:
                # JSON Export
                if st.button(
                    "📥 Download Complete Data (JSON)", use_container_width=True
                ):
                    json_data = json.dumps(result, indent=2, ensure_ascii=False)
                    st.download_button(
                        label="⬇️ Download JSON File",
                        data=json_data,
                        file_name=f"article_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json",
                        use_container_width=True,
                    )

            with export_col2:
                # Text Export
                if st.button("📄 Download Article Text", use_container_width=True):
                    text_content = f"""Title: {result.get("title", "")}

{result.get("article", "")}

---
Generated on: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
SEO Score: {result.get("seo_score", 0)}/100
Word Count: {result.get("word_count", 0)}
"""
                    st.download_button(
                        label="⬇️ Download Text File",
                        data=text_content,
                        file_name=f"article_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                        mime="text/plain",
                        use_container_width=True,
                    )

            # Additional Export Options
            st.subheader("📋 Quick Copy Options")

            copy_col1, copy_col2 = st.columns(2)

            with copy_col1:
                if st.button("Copy Title", use_container_width=True):
                    st.code(result.get("title", ""), language=None)

            with copy_col2:
                if st.button("Copy Keywords", use_container_width=True):
                    keywords = ", ".join(result.get("keywords_used", []))
                    st.code(keywords, language=None)

    # Footer
    st.markdown("---")
    st.markdown(
        "[Documentation](https://docs.crewai.com) | "
        "[GitHub](https://github.com/RaheelAnjum13)"
    )


if __name__ == "__main__":
    main()
