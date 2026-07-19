"""Scam Detection Agent - Detects phishing, fraud, and suspicious content."""

import logging
import re
from typing import Dict, Any, List
from agents.state import AgentState

logger = logging.getLogger(__name__)


class ScamAgent:
    """
    Scam Detection Agent responsible for:
    - Detecting phishing attempts
    - Identifying fake URLs
    - Analyzing suspicious language patterns
    - Calculating scam probability
    """

    # Phishing keywords
    PHISHING_KEYWORDS = [
        "verify account",
        "confirm identity",
        "update payment",
        "click here immediately",
        "urgent action required",
        "suspicious activity",
        "confirm password",
        "unusual activity",
    ]

    # Suspicious URL patterns
    SUSPICIOUS_URL_PATTERNS = [
        r"https?://[^/]*bit\.ly",
        r"https?://[^/]*tinyurl",
        r"https?://[^/]*short\.link",
        r"https?://[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}",
    ]

    @staticmethod
    def detect_phishing_indicators(content: str) -> List[str]:
        """
        Detect phishing indicators in content.
        
        Returns:
            List of detected phishing indicators
        """
        indicators = []
        content_lower = content.lower()

        for keyword in ScamAgent.PHISHING_KEYWORDS:
            if keyword in content_lower:
                indicators.append(f"Phishing keyword detected: '{keyword}'")

        # Check for urgency language
        if re.search(r"(urgent|immediately|asap|act now|limited time)", content_lower):
            indicators.append("High urgency language detected")

        # Check for requests for sensitive info
        if re.search(r"(password|credit card|ssn|social security|bank account)", content_lower):
            indicators.append("Request for sensitive information detected")

        # Check for impersonation
        if re.search(r"(on behalf of|from the office of|representing)", content_lower):
            indicators.append("Potential impersonation detected")

        return indicators

    @staticmethod
    def detect_suspicious_urls(content: str) -> List[str]:
        """
        Detect suspicious URLs in content.
        
        Returns:
            List of suspicious URLs
        """
        suspicious_urls = []

        # Extract URLs
        urls = re.findall(r"https?://[^\s]+", content)

        for url in urls:
            for pattern in ScamAgent.SUSPICIOUS_URL_PATTERNS:
                if re.match(pattern, url):
                    suspicious_urls.append(url)
                    break

        return suspicious_urls

    @staticmethod
    def analyze_language_patterns(content: str) -> List[str]:
        """
        Analyze suspicious language patterns.
        
        Returns:
            List of suspicious patterns
        """
        patterns = []

        # Check for poor grammar/spelling (common in scams)
        spelling_errors = len(re.findall(r"\b[a-z]{1,2}\s+[a-z]{1,2}\b", content.lower()))
        if spelling_errors > 5:
            patterns.append("Multiple spelling/grammar errors detected")

        # Check for generic greetings
        if re.search(r"(dear (sir|madam|customer|user)|hello there)", content.lower()):
            patterns.append("Generic greeting detected")

        # Check for emotional manipulation
        if re.search(r"(unfortunately|regret|apologize|sorry)", content.lower()):
            patterns.append("Emotional manipulation language detected")

        return patterns

    @staticmethod
    def calculate_scam_probability(
        phishing_indicators: List[str],
        suspicious_urls: List[str],
        language_patterns: List[str]
    ) -> float:
        """
        Calculate scam probability (0-100).
        
        Returns:
            Scam probability score
        """
        probability = 0.0

        # Phishing indicators (40% weight)
        probability += len(phishing_indicators) * 8

        # Suspicious URLs (35% weight)
        probability += len(suspicious_urls) * 12

        # Language patterns (25% weight)
        probability += len(language_patterns) * 6

        # Cap at 100
        return min(probability, 100.0)

    @staticmethod
    async def process(state: AgentState) -> AgentState:
        """
        Process scam detection analysis.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated agent state with scam detection results
        """
        try:
            state.add_log("ScamAgent: Starting scam detection analysis")

            content = state.document_content
            phishing_indicators = ScamAgent.detect_phishing_indicators(content)
            suspicious_urls = ScamAgent.detect_suspicious_urls(content)
            language_patterns = ScamAgent.analyze_language_patterns(content)
            scam_probability = ScamAgent.calculate_scam_probability(
                phishing_indicators,
                suspicious_urls,
                language_patterns
            )

            # Determine risk level
            if scam_probability < 25:
                risk_level = "low"
            elif scam_probability < 50:
                risk_level = "medium"
            elif scam_probability < 75:
                risk_level = "high"
            else:
                risk_level = "critical"

            state.scam_detection = {
                "scam_probability": scam_probability,
                "risk_level": risk_level,
                "phishing_indicators": phishing_indicators,
                "suspicious_urls": suspicious_urls,
                "language_patterns": language_patterns,
                "summary": f"Scam probability: {scam_probability:.1f}% - Risk level: {risk_level}",
            }

            state.risk_scores["scam"] = scam_probability
            state.add_log(f"ScamAgent: Analysis complete - Scam probability: {scam_probability:.1f}%")

            return state

        except Exception as e:
            logger.error(f"Scam agent error: {str(e)}")
            state.add_error(f"Scam detection error: {str(e)}")
            return state
