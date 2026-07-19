"""Legal Research Agent - Provides legal explanations and research."""

import logging
from typing import Dict, Any, List
from agents.state import AgentState

logger = logging.getLogger(__name__)


class LegalAgent:
    """
    Legal Research Agent responsible for:
    - Explaining legal terms and concepts
    - Identifying rights and responsibilities
    - Providing legal context
    - Generating disclaimers
    """

    # Common legal terms and explanations
    LEGAL_TERMS = {
        "indemnification": "Agreement to compensate someone for loss or damage",
        "liability": "Legal responsibility for damages or losses",
        "confidentiality": "Obligation to keep information private",
        "termination": "End of contract or agreement",
        "breach": "Violation of contract terms",
        "non-compete": "Agreement not to compete with business",
        "intellectual property": "Rights to creative or innovative work",
        "arbitration": "Process to resolve disputes outside court",
        "force majeure": "Unforeseen circumstances beyond control",
        "waiver": "Voluntary relinquishment of a right",
    }

    @staticmethod
    def identify_legal_concepts(content: str) -> List[Dict[str, str]]:
        """
        Identify legal concepts in content.
        
        Returns:
            List of identified legal concepts with explanations
        """
        concepts = []
        content_lower = content.lower()

        for term, explanation in LegalAgent.LEGAL_TERMS.items():
            if term in content_lower:
                concepts.append({
                    "term": term,
                    "explanation": explanation,
                    "found": True,
                })

        return concepts

    @staticmethod
    def extract_rights_and_responsibilities(content: str) -> Dict[str, List[str]]:
        """
        Extract rights and responsibilities from content.
        
        Returns:
            Dictionary with rights and responsibilities
        """
        rights = []
        responsibilities = []

        content_lower = content.lower()

        # Rights indicators
        if "right to" in content_lower or "entitled to" in content_lower:
            rights.append("Party has specific rights outlined in the agreement")

        if "may" in content_lower:
            rights.append("Party has discretionary rights")

        if "permitted" in content_lower:
            rights.append("Party has permission to perform certain actions")

        # Responsibilities indicators
        if "shall" in content_lower or "must" in content_lower:
            responsibilities.append("Party has mandatory obligations")

        if "required to" in content_lower:
            responsibilities.append("Party is required to perform specific duties")

        if "liable" in content_lower or "responsible for" in content_lower:
            responsibilities.append("Party bears responsibility for damages or losses")

        if "indemnify" in content_lower:
            responsibilities.append("Party must compensate other party for losses")

        return {
            "rights": rights,
            "responsibilities": responsibilities,
        }

    @staticmethod
    def generate_legal_summary(content: str) -> str:
        """
        Generate a legal summary of the document.
        
        Returns:
            Legal summary
        """
        summary = "This document appears to be a legal agreement containing terms and conditions. "

        if "employment" in content.lower():
            summary += "It includes employment-related provisions. "

        if "payment" in content.lower():
            summary += "Payment terms are specified. "

        if "confidential" in content.lower():
            summary += "Confidentiality obligations are included. "

        if "termination" in content.lower():
            summary += "Termination conditions are outlined. "

        summary += "Review all terms carefully before signing."

        return summary

    @staticmethod
    def generate_next_steps(content: str) -> List[str]:
        """
        Generate recommended next steps.
        
        Returns:
            List of recommended actions
        """
        steps = []

        steps.append("1. Read the entire document carefully")
        steps.append("2. Identify all obligations and responsibilities")
        steps.append("3. Review payment terms and conditions")
        steps.append("4. Check termination and dispute resolution clauses")

        if "signature" in content.lower():
            steps.append("5. Ensure you understand all terms before signing")

        if "legal" not in content.lower():
            steps.append("6. Consider consulting with a legal professional")

        return steps

    @staticmethod
    async def process(state: AgentState) -> AgentState:
        """
        Process legal research and analysis.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated agent state with legal analysis
        """
        try:
            state.add_log("LegalAgent: Starting legal research and analysis")

            content = state.document_content
            legal_concepts = LegalAgent.identify_legal_concepts(content)
            rights_and_responsibilities = LegalAgent.extract_rights_and_responsibilities(content)
            legal_summary = LegalAgent.generate_legal_summary(content)
            next_steps = LegalAgent.generate_next_steps(content)

            state.legal_research = {
                "legal_concepts": legal_concepts,
                "rights_and_responsibilities": rights_and_responsibilities,
                "legal_summary": legal_summary,
                "next_steps": next_steps,
                "disclaimer": "This analysis is informational only and not legal advice. Consult a qualified attorney for legal guidance.",
            }

            state.add_log(f"LegalAgent: Analysis complete - Identified {len(legal_concepts)} legal concepts")

            return state

        except Exception as e:
            logger.error(f"Legal agent error: {str(e)}")
            state.add_error(f"Legal research error: {str(e)}")
            return state
