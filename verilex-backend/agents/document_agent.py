"""Document Intelligence Agent - Extracts and analyzes document content."""

import logging
import re
from typing import Dict, Any, List
from datetime import datetime
from agents.state import AgentState

logger = logging.getLogger(__name__)


class DocumentAgent:
    """
    Document Intelligence Agent responsible for:
    - Extracting key information from documents
    - Identifying important dates and deadlines
    - Extracting names and organizations
    - Summarizing document content
    """

    @staticmethod
    def extract_dates(content: str) -> List[Dict[str, str]]:
        """
        Extract dates and deadlines from content.
        
        Returns:
            List of extracted dates
        """
        dates = []

        # Date patterns
        date_patterns = [
            (r"\d{1,2}/\d{1,2}/\d{4}", "MM/DD/YYYY"),
            (r"\d{4}-\d{1,2}-\d{1,2}", "YYYY-MM-DD"),
            (r"(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}", "Month DD, YYYY"),
        ]

        for pattern, format_type in date_patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                dates.append({
                    "date": match,
                    "format": format_type,
                })

        return dates

    @staticmethod
    def extract_entities(content: str) -> Dict[str, List[str]]:
        """
        Extract named entities (names, organizations, locations).
        
        Returns:
            Dictionary with extracted entities
        """
        entities = {
            "names": [],
            "organizations": [],
            "locations": [],
            "emails": [],
            "phone_numbers": [],
        }

        # Extract emails
        emails = re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", content)
        entities["emails"] = list(set(emails))

        # Extract phone numbers
        phones = re.findall(r"\+?1?\s*\(?[0-9]{3}\)?[\s.-]?[0-9]{3}[\s.-]?[0-9]{4}", content)
        entities["phone_numbers"] = list(set(phones))

        # Extract capitalized phrases (potential names/organizations)
        capitalized = re.findall(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b", content)
        
        # Separate into names and organizations (simple heuristic)
        for phrase in capitalized[:10]:  # Limit to first 10
            if len(phrase.split()) == 1:
                entities["names"].append(phrase)
            else:
                entities["organizations"].append(phrase)

        return entities

    @staticmethod
    def extract_money_amounts(content: str) -> List[Dict[str, Any]]:
        """
        Extract monetary amounts from content.
        
        Returns:
            List of extracted amounts
        """
        amounts = []

        # Money patterns
        patterns = [
            (r"\$[\d,]+(?:\.\d{2})?", "USD"),
            (r"£[\d,]+(?:\.\d{2})?", "GBP"),
            (r"€[\d,]+(?:\.\d{2})?", "EUR"),
        ]

        for pattern, currency in patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                amounts.append({
                    "amount": match,
                    "currency": currency,
                })

        return amounts

    @staticmethod
    def generate_summary(content: str, max_length: int = 500) -> str:
        """
        Generate a summary of document content.
        
        Returns:
            Document summary
        """
        # Simple summary: first sentences
        sentences = re.split(r'[.!?]+', content)
        summary_sentences = []
        current_length = 0

        for sentence in sentences:
            sentence = sentence.strip()
            if sentence and current_length + len(sentence) <= max_length:
                summary_sentences.append(sentence)
                current_length += len(sentence)

        return ". ".join(summary_sentences[:3]) + "."

    @staticmethod
    async def process(state: AgentState) -> AgentState:
        """
        Process document intelligence analysis.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated agent state with document intelligence
        """
        try:
            state.add_log("DocumentAgent: Starting document intelligence analysis")

            content = state.document_content
            dates = DocumentAgent.extract_dates(content)
            entities = DocumentAgent.extract_entities(content)
            money_amounts = DocumentAgent.extract_money_amounts(content)
            summary = DocumentAgent.generate_summary(content)

            state.document_intelligence = {
                "summary": summary,
                "dates": dates,
                "entities": entities,
                "money_amounts": money_amounts,
                "word_count": len(content.split()),
                "character_count": len(content),
            }

            state.extracted_data = {
                "dates": dates,
                "entities": entities,
                "money_amounts": money_amounts,
            }

            state.add_log(f"DocumentAgent: Analysis complete - Extracted {len(dates)} dates, {len(entities['names'])} names, {len(money_amounts)} amounts")

            return state

        except Exception as e:
            logger.error(f"Document agent error: {str(e)}")
            state.add_error(f"Document intelligence error: {str(e)}")
            return state
