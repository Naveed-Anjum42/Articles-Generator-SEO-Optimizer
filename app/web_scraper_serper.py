import requests
import os
from typing import List, Dict, Optional
import logging
import time
from bs4 import BeautifulSoup
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SerperScraper:
    """Web scraper using Serper API for professional web search and content extraction"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("SERPER_API_KEY")
        if not self.api_key:
            raise ValueError("Serper API key is required")

        self.session = requests.Session()
        self.session.headers.update(
            {
                "X-API-KEY": self.api_key,
                "Content-Type": "application/json",
                "User-Agent": Config.BEAUTIFULSOUP_HEADERS["User-Agent"],
            }
        )

    def search_google(self, query: str, num_results: int = 10) -> List[Dict]:
        """
        Search Google using Serper API

        Args:
            query: Search query
            num_results: Number of results to return

        Returns:
            List of search results with title, url, and snippet
        """
        try:
            payload = {
                "q": query,
                "num": min(num_results, Config.SERPER_SEARCH_RESULTS),
            }

            response = self.session.post(Config.SERPER_BASE_URL, json=payload)
            response.raise_for_status()

            data = response.json()
            results = []

            # Extract organic results
            if "organic" in data:
                for result in data["organic"][:num_results]:
                    results.append(
                        {
                            "title": result.get("title", ""),
                            "url": result.get("link", ""),
                            "snippet": result.get("snippet", ""),
                            "position": result.get("position", 0),
                        }
                    )

            # Extract news results if available
            if "news" in data and len(results) < num_results:
                for result in data["news"][: num_results - len(results)]:
                    results.append(
                        {
                            "title": result.get("title", ""),
                            "url": result.get("link", ""),
                            "snippet": result.get("snippet", ""),
                            "source": result.get("source", ""),
                            "date": result.get("date", ""),
                            "type": "news",
                        }
                    )

            logger.info(f"Found {len(results)} search results for query: {query}")
            return results

        except Exception as e:
            logger.error(f"Error searching with Serper API: {e}")
            return []

    def search_news(self, query: str, num_results: int = 10) -> List[Dict]:
        """
        Search for news articles using Serper API

        Args:
            query: Search query
            num_results: Number of results to return

        Returns:
            List of news results
        """
        try:
            payload = {
                "q": query,
                "num": min(num_results, Config.SERPER_SEARCH_RESULTS),
                "tbm": "nws",  # News search
            }

            response = self.session.post(Config.SERPER_BASE_URL, json=payload)
            response.raise_for_status()

            data = response.json()
            results = []

            if "news" in data:
                for result in data["news"][:num_results]:
                    results.append(
                        {
                            "title": result.get("title", ""),
                            "url": result.get("link", ""),
                            "snippet": result.get("snippet", ""),
                            "source": result.get("source", ""),
                            "date": result.get("date", ""),
                            "imageUrl": result.get("imageUrl", ""),
                            "type": "news",
                        }
                    )

            logger.info(f"Found {len(results)} news results for query: {query}")
            return results

        except Exception as e:
            logger.error(f"Error searching news with Serper API: {e}")
            return []

    def search_images(self, query: str, num_results: int = 10) -> List[Dict]:
        """
        Search for images using Serper API

        Args:
            query: Search query
            num_results: Number of results to return

        Returns:
            List of image results
        """
        try:
            payload = {
                "q": query,
                "num": min(num_results, Config.SERPER_SEARCH_RESULTS),
                "tbm": "isch",  # Image search
            }

            response = self.session.post(Config.SERPER_BASE_URL, json=payload)
            response.raise_for_status()

            data = response.json()
            results = []

            if "images" in data:
                for result in data["images"][:num_results]:
                    results.append(
                        {
                            "title": result.get("title", ""),
                            "imageUrl": result.get("imageUrl", ""),
                            "thumbnailUrl": result.get("thumbnailUrl", ""),
                            "source": result.get("source", ""),
                            "imageWidth": result.get("imageWidth", 0),
                            "imageHeight": result.get("imageHeight", 0),
                            "type": "image",
                        }
                    )

            logger.info(f"Found {len(results)} image results for query: {query}")
            return results

        except Exception as e:
            logger.error(f"Error searching images with Serper API: {e}")
            return []

    def extract_content(self, url: str) -> Optional[Dict]:
        """
        Extract content from a webpage

        Args:
            url: URL to extract content from

        Returns:
            Dictionary with extracted content
        """
        try:
            time.sleep(0.5)  # Rate limiting

            response = requests.get(
                url,
                headers=Config.BEAUTIFULSOUP_HEADERS,
                timeout=Config.REQUEST_TIMEOUT,
            )
            response.raise_for_status()

            soup = BeautifulSoup(response.content, "html.parser")

            # Remove unwanted elements
            for element in soup(
                ["script", "style", "nav", "footer", "aside", "header"]
            ):
                element.decompose()

            # Extract title
            title = ""
            title_elem = soup.find("title")
            if title_elem:
                title = title_elem.get_text(strip=True)

            # Extract main content
            content = ""

            # Priority selectors for main content
            content_selectors = [
                "article",
                "main",
                '[role="main"]',
                ".post-content",
                ".entry-content",
                ".article-content",
                ".main-content",
                ".content-body",
                ".post-body",
            ]

            main_content = None
            for selector in content_selectors:
                main_content = soup.select_one(selector)
                if main_content:
                    break

            if main_content:
                # Extract paragraphs and headings from main content
                text_elements = main_content.find_all(
                    ["p", "h1", "h2", "h3", "h4", "h5", "h6", "li"]
                )
                content = " ".join(
                    [
                        elem.get_text(strip=True)
                        for elem in text_elements
                        if elem.get_text(strip=True)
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

            # Extract meta information
            meta_description = ""
            meta_keywords = ""

            meta_desc = soup.find("meta", attrs={"name": "description"})
            if meta_desc:
                meta_description = meta_desc.get("content", "")

            meta_kw = soup.find("meta", attrs={"name": "keywords"})
            if meta_kw:
                meta_keywords = meta_kw.get("content", "")

            # Extract headings structure
            headings = []
            for heading in soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"]):
                headings.append(
                    {"level": heading.name, "text": heading.get_text(strip=True)}
                )

            # Extract links
            links = []
            for link in soup.find_all("a", href=True)[:10]:  # Limit to 10 links
                links.append(
                    {"text": link.get_text(strip=True), "url": link.get("href")}
                )

            result = {
                "url": url,
                "title": title,
                "content": content[:10000],  # Limit content length
                "meta_description": meta_description,
                "meta_keywords": meta_keywords,
                "headings": headings[:15],
                "links": links,
                "word_count": len(content.split()),
                "extraction_time": time.time(),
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
        Research a topic using Serper API for comprehensive data gathering

        Args:
            topic: Main topic to research
            keywords: List of related keywords
            num_sources: Number of sources to extract content from

        Returns:
            List of research data from various sources
        """
        research_data = []

        # Create diverse search queries
        search_queries = [
            f"{topic} 2025",
            f"{topic} latest trends",
            f"{topic} industry analysis",
            f"{topic} market research",
        ]

        # Add keyword-specific queries
        for keyword in keywords[:2]:  # Use first 2 keywords
            search_queries.extend([f"{topic} {keyword}", f"{keyword} trends 2025"])

        # Remove duplicates while preserving order
        seen = set()
        unique_queries = []
        for query in search_queries:
            if query.lower() not in seen:
                seen.add(query.lower())
                unique_queries.append(query)

        # Search and extract content
        for query in unique_queries[:4]:  # Limit to 4 queries
            try:
                logger.info(f"Researching: {query}")

                # Get both regular and news results
                regular_results = self.search_google(query, num_results=3)
                news_results = self.search_news(query, num_results=2)

                all_results = regular_results + news_results

                for result in all_results:
                    if len(research_data) >= num_sources:
                        break

                    # Extract content from the URL
                    content = self.extract_content(result["url"])
                    if (
                        content
                        and content["content"]
                        and len(content["content"].split()) > 50
                    ):
                        # Add search result metadata
                        content.update(
                            {
                                "search_query": query,
                                "search_snippet": result.get("snippet", ""),
                                "search_position": result.get("position", 0),
                                "result_type": result.get("type", "organic"),
                            }
                        )
                        research_data.append(content)

                if len(research_data) >= num_sources:
                    break

                time.sleep(1)  # Rate limiting between queries

            except Exception as e:
                logger.error(f"Error researching query '{query}': {e}")
                continue

        logger.info(
            f"Research completed with {len(research_data)} high-quality sources"
        )
        return research_data

    def get_trending_topics(
        self, category: str = "technology", num_topics: int = 10
    ) -> List[Dict]:
        """
        Get trending topics using Serper API

        Args:
            category: Category to get trends for
            num_topics: Number of trending topics to return

        Returns:
            List of trending topics with metadata
        """
        try:
            # Search for trending topics
            trending_queries = [
                f"{category} trends 2025",
                f"latest {category} news today",
                f"emerging {category} technologies",
            ]

            trending_data = []

            for query in trending_queries:
                # Get news results for trending topics
                news_results = self.search_news(query, num_results=5)

                for result in news_results:
                    trending_data.append(
                        {
                            "title": result["title"],
                            "url": result["url"],
                            "source": result.get("source", ""),
                            "date": result.get("date", ""),
                            "snippet": result.get("snippet", ""),
                            "category": category,
                            "query": query,
                        }
                    )

            # Remove duplicates based on title similarity
            unique_trends = []
            seen_titles = set()

            for trend in trending_data:
                title_lower = trend["title"].lower()
                if not any(
                    title_lower in seen or seen in title_lower for seen in seen_titles
                ):
                    seen_titles.add(title_lower)
                    unique_trends.append(trend)

            return unique_trends[:num_topics]

        except Exception as e:
            logger.error(f"Error getting trending topics: {e}")
            return []

    def get_related_searches(self, query: str) -> List[str]:
        """
        Get related search suggestions

        Args:
            query: Original search query

        Returns:
            List of related search terms
        """
        try:
            payload = {"q": query}
            response = self.session.post(Config.SERPER_BASE_URL, json=payload)
            response.raise_for_status()

            data = response.json()
            related_searches = []

            if "relatedSearches" in data:
                for search in data["relatedSearches"]:
                    related_searches.append(search.get("query", ""))

            return related_searches[:10]

        except Exception as e:
            logger.error(f"Error getting related searches: {e}")
            return []


# Utility functions for Serper scraper
def analyze_search_results(results: List[Dict]) -> Dict:
    """Analyze search results for insights"""
    analysis = {
        "total_results": len(results),
        "news_results": len([r for r in results if r.get("type") == "news"]),
        "organic_results": len([r for r in results if r.get("type") != "news"]),
        "sources": list(set([r.get("source", "") for r in results if r.get("source")])),
        "avg_snippet_length": sum([len(r.get("snippet", "")) for r in results])
        / len(results)
        if results
        else 0,
    }
    return analysis


def extract_entities_from_results(results: List[Dict]) -> List[str]:
    """Extract potential entities from search results"""
    import re

    all_text = " ".join(
        [f"{r.get('title', '')} {r.get('snippet', '')}" for r in results]
    )

    # Simple entity extraction (can be enhanced with NLP libraries)
    # Extract capitalized words (potential proper nouns)
    entities = re.findall(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b", all_text)

    # Remove common words and return unique entities
    common_words = {"The", "This", "That", "These", "Those", "And", "But", "For", "Or"}
    entities = [e for e in set(entities) if e not in common_words]

    return entities[:20]  # Return top 20 entities
