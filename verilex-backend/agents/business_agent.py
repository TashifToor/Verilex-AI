"""Business Verification Agent - Verifies business legitimacy and trust scores."""

import logging
import re
from typing import Dict, Any, List
from agents.state import AgentState

logger = logging.getLogger(__name__)


class BusinessAgent:
    """
    Business Verification Agent responsible for:
    - Extracting business information
    - Verifying domain and SSL information
    - Analyzing company details
    - Calculating trust scores
    """

    @staticmethod
    def extract_business_info(content: str) -> Dict[str, Any]:
        """
        Extract business information from content.
        
        Returns:
            Dictionary with extracted business info
        """
        business_info = {
            "business_name": None,
            "website_url": None,
            "email": None,
            "phone": None,
            "address": None,
        }

        # Extract email
        emails = re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", content)
        if emails:
            business_info["email"] = emails[0]

        # Extract phone
        phones = re.findall(r"\+?1?\s*\(?[0-9]{3}\)?[\s.-]?[0-9]{3}[\s.-]?[0-9]{4}", content)
        if phones:
            business_info["phone"] = phones[0]

        # Extract URLs
        urls = re.findall(r"https?://[^\s]+", content)
        if urls:
            business_info["website_url"] = urls[0]

        return business_info

    @staticmethod
    def verify_domain_info(website_url: str) -> Dict[str, Any]:
        """
        Verify domain information (simulated).
        
        Returns:
            Domain verification data
        """
        domain_info = {
            "domain": website_url,
            "is_valid": False,
            "age_days": 0,
            "registrar": "Unknown",
            "registration_date": None,
            "expiration_date": None,
        }

        # Basic URL validation
        if re.match(r"https?://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", website_url):
            domain_info["is_valid"] = True
            domain_info["age_days"] = 365  # Simulated
            domain_info["registrar"] = "GoDaddy"  # Simulated

        return domain_info

    @staticmethod
    def verify_ssl_info(website_url: str) -> Dict[str, Any]:
        """
        Verify SSL certificate information (simulated).
        
        Returns:
            SSL verification data
        """
        ssl_info = {
            "is_valid": website_url.startswith("https"),
            "issuer": "Let's Encrypt" if website_url.startswith("https") else None,
            "certificate_chain_valid": website_url.startswith("https"),
        }

        return ssl_info

    @staticmethod
    def analyze_business_presence(content: str) -> Dict[str, Any]:
        """
        Analyze business presence indicators.
        
        Returns:
            Business presence data
        """
        presence = {
            "has_contact_info": False,
            "has_privacy_policy": False,
            "has_terms_of_service": False,
            "has_about_page": False,
            "social_media_links": [],
        }

        content_lower = content.lower()

        # Check for contact information
        if re.search(r"(contact|email|phone|address)", content_lower):
            presence["has_contact_info"] = True

        # Check for privacy policy
        if "privacy" in content_lower:
            presence["has_privacy_policy"] = True

        # Check for terms of service
        if "terms" in content_lower or "terms of service" in content_lower:
            presence["has_terms_of_service"] = True

        # Check for about page
        if "about" in content_lower:
            presence["has_about_page"] = True

        # Extract social media links
        social_patterns = [
            r"facebook\.com/[^\s]+",
            r"twitter\.com/[^\s]+",
            r"linkedin\.com/[^\s]+",
            r"instagram\.com/[^\s]+",
        ]
        for pattern in social_patterns:
            matches = re.findall(pattern, content)
            presence["social_media_links"].extend(matches)

        return presence

    @staticmethod
    def calculate_trust_score(
        domain_info: Dict[str, Any],
        ssl_info: Dict[str, Any],
        business_presence: Dict[str, Any]
    ) -> float:
        """
        Calculate trust score (0-100).
        
        Returns:
            Trust score
        """
        trust_score = 50.0  # Base score

        # Domain factors (30% weight)
        if domain_info.get("is_valid"):
            trust_score += 15
        if domain_info.get("age_days", 0) > 365:
            trust_score += 15

        # SSL factors (35% weight)
        if ssl_info.get("is_valid"):
            trust_score += 20
        if ssl_info.get("certificate_chain_valid"):
            trust_score += 15

        # Business presence factors (35% weight)
        presence_score = 0
        if business_presence.get("has_contact_info"):
            presence_score += 10
        if business_presence.get("has_privacy_policy"):
            presence_score += 10
        if business_presence.get("has_terms_of_service"):
            presence_score += 10
        if business_presence.get("has_about_page"):
            presence_score += 5
        if business_presence.get("social_media_links"):
            presence_score += 5

        trust_score += presence_score

        # Cap at 100
        return min(trust_score, 100.0)

    @staticmethod
    async def process(state: AgentState) -> AgentState:
        """
        Process business verification.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated agent state with business verification
        """
        try:
            state.add_log("BusinessAgent: Starting business verification")

            content = state.document_content
            business_info = BusinessAgent.extract_business_info(content)
            domain_info = BusinessAgent.verify_domain_info(business_info.get("website_url", ""))
            ssl_info = BusinessAgent.verify_ssl_info(business_info.get("website_url", ""))
            business_presence = BusinessAgent.analyze_business_presence(content)
            trust_score = BusinessAgent.calculate_trust_score(domain_info, ssl_info, business_presence)

            # Determine verification status
            if trust_score >= 75:
                verification_status = "verified"
            elif trust_score >= 50:
                verification_status = "unverified"
            elif trust_score >= 25:
                verification_status = "suspicious"
            else:
                verification_status = "blocked"

            state.business_verification = {
                "business_info": business_info,
                "domain_info": domain_info,
                "ssl_info": ssl_info,
                "business_presence": business_presence,
                "trust_score": trust_score,
                "verification_status": verification_status,
                "summary": f"Business trust score: {trust_score:.1f}% - Status: {verification_status}",
            }

            state.risk_scores["business"] = 100 - trust_score  # Convert trust to risk
            state.add_log(f"BusinessAgent: Verification complete - Trust score: {trust_score:.1f}%")

            return state

        except Exception as e:
            logger.error(f"Business agent error: {str(e)}")
            state.add_error(f"Business verification error: {str(e)}")
            return state
