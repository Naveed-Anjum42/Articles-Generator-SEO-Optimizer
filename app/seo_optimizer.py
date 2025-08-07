import re
import math
from typing import Dict, List, Tuple, Optional
from collections import Counter
from config import Config
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SEOOptimizer:
    """SEO analysis and optimization utility"""

    def __init__(self):
        self.stop_words = Config.STOP_WORDS

    def analyze_content(
        self, content: str, title: str, keywords: List[str], meta_description: str = ""
    ) -> Dict:
        """
        Comprehensive SEO analysis of content

        Args:
            content: Article content
            title: Article title
            keywords: Target keywords
            meta_description: Meta description

        Returns:
            SEO analysis results
        """
        try:
            analysis = {
                "seo_score": 0,
                "keyword_analysis": {},
                "content_analysis": {},
                "title_analysis": {},
                "meta_analysis": {},
                "recommendations": [],
                "readability": {},
            }

            # Analyze keywords
            keyword_analysis = self._analyze_keywords(content, title, keywords)
            analysis["keyword_analysis"] = keyword_analysis

            # Analyze content structure
            content_analysis = self._analyze_content_structure(content)
            analysis["content_analysis"] = content_analysis

            # Analyze title
            title_analysis = self._analyze_title(title, keywords)
            analysis["title_analysis"] = title_analysis

            # Analyze meta description
            meta_analysis = self._analyze_meta_description(meta_description, keywords)
            analysis["meta_analysis"] = meta_analysis

            # Calculate readability
            readability = self._calculate_readability(content)
            analysis["readability"] = readability

            # Generate recommendations
            recommendations = self._generate_recommendations(analysis)
            analysis["recommendations"] = recommendations

            # Calculate overall SEO score
            seo_score = self._calculate_seo_score(analysis)
            analysis["seo_score"] = seo_score

            logger.info(f"SEO analysis completed. Score: {seo_score}/100")
            return analysis

        except Exception as e:
            logger.error(f"Error in SEO analysis: {e}")
            return {"error": str(e)}

    def _analyze_keywords(self, content: str, title: str, keywords: List[str]) -> Dict:
        """Analyze keyword usage and density"""
        try:
            content_lower = content.lower()
            title_lower = title.lower()
            word_count = len(content.split())

            keyword_analysis = {
                "density": {},
                "title_usage": {},
                "frequency": {},
                "distribution": {},
                "primary_keyword_density": 0,
                "total_keyword_usage": 0,
            }

            total_keyword_mentions = 0

            for i, keyword in enumerate(keywords):
                keyword_lower = keyword.lower()

                # Count frequency in content
                content_count = len(
                    re.findall(r"\b" + re.escape(keyword_lower) + r"\b", content_lower)
                )

                # Check title usage
                in_title = keyword_lower in title_lower

                # Calculate density
                density = (content_count / word_count) * 100 if word_count > 0 else 0

                # Analyze distribution (check if keyword appears in different sections)
                content_parts = content_lower.split()
                part_size = len(content_parts) // 3

                first_third = " ".join(content_parts[:part_size])
                middle_third = " ".join(content_parts[part_size : 2 * part_size])
                last_third = " ".join(content_parts[2 * part_size :])

                distribution = {
                    "first_third": keyword_lower in first_third,
                    "middle_third": keyword_lower in middle_third,
                    "last_third": keyword_lower in last_third,
                }

                keyword_analysis["density"][keyword] = round(density, 2)
                keyword_analysis["title_usage"][keyword] = in_title
                keyword_analysis["frequency"][keyword] = content_count
                keyword_analysis["distribution"][keyword] = distribution

                total_keyword_mentions += content_count

                # Primary keyword (first one) gets special treatment
                if i == 0:
                    keyword_analysis["primary_keyword_density"] = round(density, 2)

            keyword_analysis["total_keyword_usage"] = total_keyword_mentions
            return keyword_analysis

        except Exception as e:
            logger.error(f"Error in keyword analysis: {e}")
            return {}

    def _analyze_content_structure(self, content: str) -> Dict:
        """Analyze content structure and formatting"""
        try:
            # Count words, sentences, paragraphs
            word_count = len(content.split())
            sentence_count = len(re.findall(r"[.!?]+", content))
            paragraph_count = len([p for p in content.split("\n\n") if p.strip()])

            # Find headings (assuming they start with #)
            headings = re.findall(r"^#+\s+(.+)$", content, re.MULTILINE)
            heading_count = len(headings)

            # Check for lists
            bullet_lists = len(re.findall(r"^\s*[-*•]\s+", content, re.MULTILINE))
            numbered_lists = len(re.findall(r"^\s*\d+\.\s+", content, re.MULTILINE))

            # Calculate average words per sentence
            avg_words_per_sentence = (
                word_count / sentence_count if sentence_count > 0 else 0
            )

            # Calculate average sentences per paragraph
            avg_sentences_per_paragraph = (
                sentence_count / paragraph_count if paragraph_count > 0 else 0
            )

            structure_analysis = {
                "word_count": word_count,
                "sentence_count": sentence_count,
                "paragraph_count": paragraph_count,
                "heading_count": heading_count,
                "headings": headings,
                "bullet_lists": bullet_lists,
                "numbered_lists": numbered_lists,
                "avg_words_per_sentence": round(avg_words_per_sentence, 1),
                "avg_sentences_per_paragraph": round(avg_sentences_per_paragraph, 1),
                "content_length_category": self._categorize_content_length(word_count),
            }

            return structure_analysis

        except Exception as e:
            logger.error(f"Error in content structure analysis: {e}")
            return {}

    def _analyze_title(self, title: str, keywords: List[str]) -> Dict:
        """Analyze title SEO optimization"""
        try:
            title_length = len(title)
            word_count = len(title.split())

            # Check if primary keyword is in title
            primary_keyword_in_title = False
            if keywords:
                primary_keyword_in_title = keywords[0].lower() in title.lower()

            # Check title length optimization
            title_length_optimal = 50 <= title_length <= 60

            # Check for power words
            power_words = [
                "ultimate",
                "complete",
                "guide",
                "best",
                "top",
                "essential",
                "proven",
                "effective",
                "amazing",
                "incredible",
                "powerful",
            ]
            has_power_words = any(word in title.lower() for word in power_words)

            title_analysis = {
                "length": title_length,
                "word_count": word_count,
                "length_optimal": title_length_optimal,
                "primary_keyword_present": primary_keyword_in_title,
                "has_power_words": has_power_words,
                "readability_score": self._calculate_title_readability(title),
            }

            return title_analysis

        except Exception as e:
            logger.error(f"Error in title analysis: {e}")
            return {}

    def _analyze_meta_description(
        self, meta_description: str, keywords: List[str]
    ) -> Dict:
        """Analyze meta description optimization"""
        try:
            if not meta_description:
                return {
                    "length": 0,
                    "optimal_length": False,
                    "keyword_present": False,
                    "call_to_action": False,
                }

            length = len(meta_description)
            optimal_length = 150 <= length <= 160

            # Check if keywords are present
            keyword_present = False
            if keywords:
                keyword_present = any(
                    kw.lower() in meta_description.lower() for kw in keywords[:2]
                )

            # Check for call-to-action words
            cta_words = [
                "learn",
                "discover",
                "find out",
                "read more",
                "get",
                "download",
                "try",
            ]
            has_cta = any(word in meta_description.lower() for word in cta_words)

            meta_analysis = {
                "length": length,
                "optimal_length": optimal_length,
                "keyword_present": keyword_present,
                "call_to_action": has_cta,
            }

            return meta_analysis

        except Exception as e:
            logger.error(f"Error in meta description analysis: {e}")
            return {}

    def _calculate_readability(self, content: str) -> Dict:
        """Calculate readability metrics"""
        try:
            # Basic readability calculations
            words = content.split()
            sentences = re.split(r"[.!?]+", content)
            sentences = [s for s in sentences if s.strip()]

            if not words or not sentences:
                return {"score": 0, "level": "unknown"}

            avg_sentence_length = len(words) / len(sentences)

            # Count syllables (simplified approach)
            syllable_count = sum(self._count_syllables(word) for word in words)
            avg_syllables_per_word = syllable_count / len(words)

            # Simplified Flesch Reading Ease Score
            flesch_score = (
                206.835
                - (1.015 * avg_sentence_length)
                - (84.6 * avg_syllables_per_word)
            )
            flesch_score = max(0, min(100, flesch_score))  # Clamp between 0 and 100

            # Determine reading level
            if flesch_score >= 90:
                level = "Very Easy"
            elif flesch_score >= 80:
                level = "Easy"
            elif flesch_score >= 70:
                level = "Fairly Easy"
            elif flesch_score >= 60:
                level = "Standard"
            elif flesch_score >= 50:
                level = "Fairly Difficult"
            elif flesch_score >= 30:
                level = "Difficult"
            else:
                level = "Very Difficult"

            readability = {
                "flesch_score": round(flesch_score, 1),
                "level": level,
                "avg_sentence_length": round(avg_sentence_length, 1),
                "avg_syllables_per_word": round(avg_syllables_per_word, 1),
            }

            return readability

        except Exception as e:
            logger.error(f"Error in readability calculation: {e}")
            return {"score": 0, "level": "unknown"}

    def _count_syllables(self, word: str) -> int:
        """Count syllables in a word (simplified approach)"""
        word = word.lower().strip(".,!?;:")
        if not word:
            return 0

        # Simple syllable counting rules
        vowels = "aeiouy"
        syllable_count = 0
        prev_was_vowel = False

        for char in word:
            is_vowel = char in vowels
            if is_vowel and not prev_was_vowel:
                syllable_count += 1
            prev_was_vowel = is_vowel

        # Handle silent 'e'
        if word.endswith("e") and syllable_count > 1:
            syllable_count -= 1

        return max(1, syllable_count)  # Every word has at least 1 syllable

    def _generate_recommendations(self, analysis: Dict) -> List[str]:
        """Generate SEO recommendations based on analysis"""
        recommendations = []

        try:
            # Keyword recommendations
            if "keyword_analysis" in analysis:
                kw_analysis = analysis["keyword_analysis"]

                if kw_analysis.get("primary_keyword_density", 0) < 1.0:
                    recommendations.append(
                        "Increase primary keyword density to 1-3% for better optimization"
                    )
                elif kw_analysis.get("primary_keyword_density", 0) > 3.0:
                    recommendations.append(
                        "Reduce primary keyword density to avoid keyword stuffing"
                    )

                if not any(kw_analysis.get("title_usage", {}).values()):
                    recommendations.append("Include target keywords in the title")

            # Content structure recommendations
            if "content_analysis" in analysis:
                content_analysis = analysis["content_analysis"]

                if content_analysis.get("word_count", 0) < Config.MIN_WORD_COUNT:
                    recommendations.append(
                        f"Increase content length to at least {Config.MIN_WORD_COUNT} words"
                    )

                if content_analysis.get("heading_count", 0) < 3:
                    recommendations.append(
                        "Add more headings (H2, H3) to improve content structure"
                    )

                if content_analysis.get("avg_words_per_sentence", 0) > 20:
                    recommendations.append(
                        "Reduce average sentence length for better readability"
                    )

            # Title recommendations
            if "title_analysis" in analysis:
                title_analysis = analysis["title_analysis"]

                if not title_analysis.get("length_optimal", False):
                    recommendations.append("Optimize title length to 50-60 characters")

                if not title_analysis.get("primary_keyword_present", False):
                    recommendations.append("Include primary keyword in the title")

            # Meta description recommendations
            if "meta_analysis" in analysis:
                meta_analysis = analysis["meta_analysis"]

                if not meta_analysis.get("optimal_length", False):
                    recommendations.append(
                        "Optimize meta description to 150-160 characters"
                    )

                if not meta_analysis.get("keyword_present", False):
                    recommendations.append(
                        "Include target keywords in meta description"
                    )

                if not meta_analysis.get("call_to_action", False):
                    recommendations.append("Add a call-to-action in meta description")

            # Readability recommendations
            if "readability" in analysis:
                readability = analysis["readability"]

                if readability.get("flesch_score", 0) < 60:
                    recommendations.append(
                        "Improve readability by using shorter sentences and simpler words"
                    )

            # General recommendations
            recommendations.extend(
                [
                    "Add internal links to related content",
                    "Include relevant external links to authoritative sources",
                    "Optimize images with alt text containing keywords",
                    "Ensure mobile-friendly formatting",
                ]
            )

            return recommendations[:10]  # Limit to top 10 recommendations

        except Exception as e:
            logger.error(f"Error generating recommendations: {e}")
            return ["Error generating recommendations"]

    def _calculate_seo_score(self, analysis: Dict) -> int:
        """Calculate overall SEO score (0-100)"""
        try:
            score = 0
            max_score = 100

            # Keyword optimization (30 points)
            if "keyword_analysis" in analysis:
                kw_analysis = analysis["keyword_analysis"]
                primary_density = kw_analysis.get("primary_keyword_density", 0)

                if 1.0 <= primary_density <= 3.0:
                    score += 15
                elif 0.5 <= primary_density < 1.0 or 3.0 < primary_density <= 4.0:
                    score += 10
                elif primary_density > 0:
                    score += 5

                if any(kw_analysis.get("title_usage", {}).values()):
                    score += 10

                if kw_analysis.get("total_keyword_usage", 0) > 0:
                    score += 5

            # Content quality (25 points)
            if "content_analysis" in analysis:
                content_analysis = analysis["content_analysis"]
                word_count = content_analysis.get("word_count", 0)

                if word_count >= 1000:
                    score += 15
                elif word_count >= 500:
                    score += 10
                elif word_count >= 300:
                    score += 5

                if content_analysis.get("heading_count", 0) >= 3:
                    score += 5

                if content_analysis.get("avg_words_per_sentence", 0) <= 20:
                    score += 5

            # Title optimization (20 points)
            if "title_analysis" in analysis:
                title_analysis = analysis["title_analysis"]

                if title_analysis.get("length_optimal", False):
                    score += 10

                if title_analysis.get("primary_keyword_present", False):
                    score += 10

            # Meta description (15 points)
            if "meta_analysis" in analysis:
                meta_analysis = analysis["meta_analysis"]

                if meta_analysis.get("optimal_length", False):
                    score += 8

                if meta_analysis.get("keyword_present", False):
                    score += 7

            # Readability (10 points)
            if "readability" in analysis:
                readability = analysis["readability"]
                flesch_score = readability.get("flesch_score", 0)

                if flesch_score >= 60:
                    score += 10
                elif flesch_score >= 50:
                    score += 7
                elif flesch_score >= 30:
                    score += 4

            return min(score, max_score)

        except Exception as e:
            logger.error(f"Error calculating SEO score: {e}")
            return 0

    def _categorize_content_length(self, word_count: int) -> str:
        """Categorize content length"""
        if word_count < 300:
            return "Short"
        elif word_count < 1000:
            return "Medium"
        elif word_count < 2000:
            return "Long"
        else:
            return "Very Long"

    def _calculate_title_readability(self, title: str) -> float:
        """Calculate title readability score"""
        words = title.split()
        if not words:
            return 0

        # Simple readability based on word length and count
        avg_word_length = sum(len(word.strip(".,!?;:")) for word in words) / len(words)
        word_count = len(words)

        # Penalize very long titles and complex words
        readability = 100 - (avg_word_length * 5) - (max(0, word_count - 10) * 3)
        return max(0, min(100, readability))


# Utility functions
def extract_keywords_from_text(text: str, num_keywords: int = 20) -> List[str]:
    """Extract potential keywords from text"""
    words = re.findall(r"\b[a-zA-Z]{3,}\b", text.lower())
    filtered_words = [word for word in words if word not in Config.STOP_WORDS]

    word_counts = Counter(filtered_words)
    return [word for word, count in word_counts.most_common(num_keywords)]


def suggest_meta_description(
    content: str, keywords: List[str], max_length: int = 160
) -> str:
    """Generate meta description suggestion"""
    sentences = re.split(r"[.!?]+", content)
    first_sentence = sentences[0].strip() if sentences else ""

    # Try to include primary keyword
    if keywords and keywords[0].lower() not in first_sentence.lower():
        if len(first_sentence) + len(keywords[0]) + 10 < max_length:
            first_sentence = f"{keywords[0]} - {first_sentence}"

    # Truncate if too long
    if len(first_sentence) > max_length:
        first_sentence = first_sentence[: max_length - 3] + "..."

    return first_sentence
