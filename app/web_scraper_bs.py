import requests
from bs4 import BeautifulSoup
import time
import random
from urllib.parse import urljoin, urlparse
from typing import List, Dict, Optional
import logging
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BeautifulSoupScraper:
    """Web scraper using BeautifulSoup for free web search and content extraction"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(Config.BEAUTIFULSOUP_HEADERS)

    def search_google(self, query: str, num_results: int = 10) -> List[Dict]:
        """
        Search Google using BeautifulSoup and extract results

        Args:
            query: Search query
            num_results: Number of results to return

        Returns:
            List of search results with title, url, and snippet
        """
        try:
            # Format Google search URL
            search_url = f"https://www.google.com/search?q={query}&num={num_results}"

            # Add random delay to avoid being blocked
            time.sleep(random.uniform(1, 3))

            response = self.session.get(search_url, timeout=Config.REQUEST_TIMEOUT)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, "html.parser")
            results = []

            # Find search result containers
            search_containers = soup.find_all("div", class_="g")

            for container in search_containers[:num_results]:
                try:
                    # Extract title and URL
                    title_elem = container.find("h3")
                    link_elem = container.find("a")
                    snippet_elem = container.find("span", class_=["aCOpRe", "st"])

                    if title_elem and link_elem:
                        title = title_elem.get_text(strip=True)
                        url = link_elem.get("href")

                        # Clean URL (remove Google redirect)
                        if url.startswith("/url?q="):
                            url = url.split("/url?q=")[1].split("&")[0]

                        snippet = (
                            snippet_elem.get_text(strip=True) if snippet_elem else ""
                        )

                        if self._is_valid_url(url):
                            results.append(
                                {"title": title, "url": url, "snippet": snippet}
                            )

                except Exception as e:
                    logger.warning(f"Error parsing search result: {e}")
                    continue

            logger.info(f"Found {len(results)} search results for query: {query}")
            return results

        except Exception as e:
            logger.error(f"Error searching Google: {e}")
            return []

    def extract_content(self, url: str) -> Optional[Dict]:
        """
        Extract content from a webpage

        Args:
            url: URL to extract content from

        Returns:
            Dictionary with extracted content including title, text, and metadata
        """
        try:
            # Add random delay
            time.sleep(random.uniform(1, 2))

            response = self.session.get(url, timeout=Config.REQUEST_TIMEOUT)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, "html.parser")

            # Remove script and style elements
            for script in soup(["script", "style", "nav", "footer", "aside"]):
                script.decompose()

            # Extract title
            title = ""
            title_elem = soup.find("title")
            if title_elem:
                title = title_elem.get_text(strip=True)

            # Extract main content
            content = ""

            # Try to find main content areas
            main_selectors = [
                "main",
                "article",
                '[role="main"]',
                ".main-content",
                ".post-content",
                ".entry-content",
                ".article-content",
                ".content",
            ]

            main_content = None
            for selector in main_selectors:
                main_content = soup.select_one(selector)
                if main_content:
                    break

            if main_content:
                # Extract text from main content area
                paragraphs = main_content.find_all(
                    ["p", "h1", "h2", "h3", "h4", "h5", "h6"]
                )
                content = " ".join(
                    [
                        p.get_text(strip=True)
                        for p in paragraphs
                        if p.get_text(strip=True)
                    ]
                )
            else:
                # Fallback: extract all paragraphs
                paragraphs = soup.find_all("p")
                content = " ".join(
                    [
                        p.get_text(strip=True)
                        for p in paragraphs
                        if p.get_text(strip=True)
                    ]
                )

            # Extract meta description
            meta_description = ""
            meta_desc = soup.find("meta", attrs={"name": "description"})
            if meta_desc:
                meta_description = meta_desc.get("content", "")

            # Extract headings
            headings = []
            for heading in soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"]):
                headings.append(
                    {"level": heading.name, "text": heading.get_text(strip=True)}
                )

            result = {
                "url": url,
                "title": title,
                "content": content[:5000],  # Limit content length
                "meta_description": meta_description,
                "headings": headings[:10],  # Limit number of headings
                "word_count": len(content.split()),
            }

            logger.info(f"Extracted {len(content.split())} words from {url}")
            return result

        except Exception as e:
            logger.error(f"Error extracting content from {url}: {e}")
            return None

    def research_topic(
        self, topic: str, keywords: List[str], num_sources: int = 5
    ) -> List[Dict]:
        """
        Research a topic by searching and extracting content from multiple sources

        Args:
            topic: Main topic to research
            keywords: List of related keywords
            num_sources: Number of sources to extract content from

        Returns:
            List of extracted content from various sources
        """
        research_data = []

        # Create search queries
        search_queries = [
            topic,
            f"{topic} 2025",
            f"{topic} latest trends",
            f"{topic} news",
        ]

        # Add keyword-based queries
        for keyword in keywords[:3]:  # Limit to first 3 keywords
            search_queries.append(f"{topic} {keyword}")

        # Remove duplicates
        search_queries = list(set(search_queries))

        for query in search_queries[:3]:  # Limit to 3 queries to avoid being blocked
            try:
                logger.info(f"Searching for: {query}")
                search_results = self.search_google(query, num_results=5)

                for result in search_results[
                    :2
                ]:  # Extract content from top 2 results per query
                    if len(research_data) >= num_sources:
                        break

                    content = self.extract_content(result["url"])
                    if content and content["content"]:
                        research_data.append(content)

                if len(research_data) >= num_sources:
                    break

            except Exception as e:
                logger.error(f"Error researching query '{query}': {e}")
                continue

        logger.info(f"Completed research with {len(research_data)} sources")
        return research_data

    def get_trending_topics(self, category: str = "technology") -> List[str]:
        """
        Get trending topics from Google Trends (simplified version)

        Args:
            category: Category to get trends for

        Returns:
            List of trending topics
        """
        try:
            # Simple approach: search for trending topics
            search_queries = [
                f"{category} trends 2025",
                f"latest {category} news",
                f"{category} innovations",
            ]

            trending_topics = []

            for query in search_queries:
                results = self.search_google(query, num_results=3)
                for result in results:
                    # Extract potential topics from titles
                    title_words = result["title"].split()
                    # Simple topic extraction logic
                    if len(title_words) > 2:
                        trending_topics.append(result["title"])

            return trending_topics[:10]  # Return top 10

        except Exception as e:
            logger.error(f"Error getting trending topics: {e}")
            return []

    def _is_valid_url(self, url: str) -> bool:
        """Check if URL is valid and not a Google internal link"""
        try:
            parsed = urlparse(url)
            return (
                parsed.scheme in ["http", "https"]
                and parsed.netloc
                and "google.com" not in parsed.netloc
                and not url.startswith("/search")
                and not url.startswith("#")
            )
        except:
            return False

    def close(self):
        """Close the session"""
        self.session.close()


# Utility functions for the scraper
def clean_text(text: str) -> str:
    """Clean extracted text"""
    import re

    # Remove extra whitespace
    text = re.sub(r"\s+", " ", text)
    # Remove special characters but keep basic punctuation
    text = re.sub(r'[^\w\s.,!?;:\-()"]', "", text)
    return text.strip()


def extract_keywords_from_content(content: str, num_keywords: int = 10) -> List[str]:
    """Extract potential keywords from content"""
    import re
    from collections import Counter

    # Simple keyword extraction
    words = re.findall(r"\b[a-zA-Z]{3,}\b", content.lower())
    # Remove common stop words
    filtered_words = [word for word in words if word not in Config.STOP_WORDS]

    # Get most common words
    word_counts = Counter(filtered_words)
    keywords = [word for word, count in word_counts.most_common(num_keywords)]

    return keywords
