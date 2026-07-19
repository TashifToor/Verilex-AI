"""Contract Intelligence Agent - Analyzes contracts for risks and clauses."""

import logging
from typing import Dict, Any, List
from agents.state import AgentState

logger = logging.getLogger(__name__)


class ContractAgent:
    """
    Contract Intelligence Agent responsible for:
    - Analyzing contract terms and conditions
    - Identifying hidden and missing clauses
    - Calculating contract risk scores
    - Providing improvement suggestions
    """

    # Common contract types
    CONTRACT_TYPES = [
        "employment_contract",
        "nda",
        "rental_agreement",
        "freelance_agreement",
        "partnership_agreement",
        "service_agreement",
        "sales_agreement",
    ]

    # Critical clauses to check
    CRITICAL_CLAUSES = [
        "termination",
        "liability",
        "confidentiality",
        "payment",
        "dispute_resolution",
        "intellectual_property",
        "non_compete",
        "indemnification",
    ]

    @staticmethod
    def extract_contract_type(content: str) -> str:
        """Extract contract type from content."""
        content_lower = content.lower()
        for contract_type in ContractAgent.CONTRACT_TYPES:
            if contract_type.replace("_", " ") in content_lower:
                return contract_type
        return "unknown"

    @staticmethod
    def identify_hidden_clauses(content: str) -> List[str]:
        """
        Identify potentially hidden or buried clauses.
        
        Returns:
            List of identified hidden clauses
        """
        hidden_clauses = []
        
        # Simulate clause detection
        if "small print" in content.lower():
            hidden_clauses.append("Terms in small print may contain unfavorable conditions")
        
        if "appendix" in content.lower() or "schedule" in content.lower():
            hidden_clauses.append("Important terms may be buried in appendices")
        
        if "hereby waive" in content.lower():
            hidden_clauses.append("Waiver clause detected - review carefully")
        
        if "sole discretion" in content.lower():
            hidden_clauses.append("Unilateral discretion clause - may be unfavorable")

        return hidden_clauses

    @staticmethod
    def identify_missing_clauses(content: str) -> List[str]:
        """
        Identify missing important clauses.
        
        Returns:
            List of missing clauses
        """
        missing_clauses = []
        content_lower = content.lower()

        for clause in ContractAgent.CRITICAL_CLAUSES:
            if clause not in content_lower:
                missing_clauses.append(f"Missing {clause.replace('_', ' ')} clause")

        return missing_clauses

    @staticmethod
    def calculate_risk_score(
        hidden_clauses: List[str],
        missing_clauses: List[str],
        content_length: int
    ) -> float:
        """
        Calculate contract risk score (0-100).
        
        Returns:
            Risk score
        """
        risk_score = 50.0  # Base score

        # Adjust for hidden clauses
        risk_score += len(hidden_clauses) * 5

        # Adjust for missing clauses
        risk_score += len(missing_clauses) * 3

        # Adjust for content length (very short contracts are riskier)
        if content_length < 500:
            risk_score += 10

        # Cap at 100
        return min(risk_score, 100.0)

    @staticmethod
    def generate_suggestions(
        hidden_clauses: List[str],
        missing_clauses: List[str]
    ) -> List[str]:
        """Generate improvement suggestions."""
        suggestions = []

        if hidden_clauses:
            suggestions.append("Review all clauses carefully, especially those in small print")

        if missing_clauses:
            suggestions.append("Request additions for missing critical clauses")

        if "termination" in [c.lower() for c in missing_clauses]:
            suggestions.append("Add clear termination conditions and notice periods")

        if "liability" in [c.lower() for c in missing_clauses]:
            suggestions.append("Define liability limits and indemnification")

        return suggestions

    @staticmethod
    async def process(state: AgentState) -> AgentState:
        """
        Process contract analysis.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated agent state with contract analysis
        """
        try:
            state.add_log("ContractAgent: Starting contract analysis")

            content = state.document_content
            contract_type = ContractAgent.extract_contract_type(content)
            hidden_clauses = ContractAgent.identify_hidden_clauses(content)
            missing_clauses = ContractAgent.identify_missing_clauses(content)
            risk_score = ContractAgent.calculate_risk_score(
                hidden_clauses,
                missing_clauses,
                len(content)
            )
            suggestions = ContractAgent.generate_suggestions(hidden_clauses, missing_clauses)

            # Determine risk level
            if risk_score < 30:
                risk_level = "low"
            elif risk_score < 60:
                risk_level = "medium"
            elif risk_score < 85:
                risk_level = "high"
            else:
                risk_level = "critical"

            state.contract_analysis = {
                "contract_type": contract_type,
                "hidden_clauses": hidden_clauses,
                "missing_clauses": missing_clauses,
                "risk_score": risk_score,
                "risk_level": risk_level,
                "suggestions": suggestions,
                "summary": f"Contract identified as {contract_type} with {risk_level} risk level",
            }

            state.risk_scores["contract"] = risk_score
            state.add_log(f"ContractAgent: Analysis complete - Risk score: {risk_score}")

            return state

        except Exception as e:
            logger.error(f"Contract agent error: {str(e)}")
            state.add_error(f"Contract analysis error: {str(e)}")
            return state
