"""Risk Assessment Agent - Aggregates and assesses overall risk."""

import logging
from typing import Dict, Any
from agents.state import AgentState

logger = logging.getLogger(__name__)


class RiskAgent:
    """
    Risk Assessment Agent responsible for:
    - Aggregating risk scores from all agents
    - Calculating overall risk score
    - Determining confidence levels
    - Setting priority levels
    """

    @staticmethod
    def aggregate_risk_scores(risk_scores: Dict[str, float]) -> float:
        """
        Aggregate individual risk scores into overall score.
        
        Args:
            risk_scores: Dictionary of risk scores from agents
            
        Returns:
            Overall risk score (0-100)
        """
        if not risk_scores:
            return 50.0

        # Weighted average of risk scores
        weights = {
            "contract": 0.25,
            "scam": 0.35,
            "business": 0.20,
            "document": 0.10,
            "legal": 0.10,
        }

        total_score = 0.0
        total_weight = 0.0

        for agent_type, score in risk_scores.items():
            weight = weights.get(agent_type, 0.1)
            total_score += score * weight
            total_weight += weight

        if total_weight > 0:
            return total_score / total_weight
        return 50.0

    @staticmethod
    def calculate_confidence_score(risk_scores: Dict[str, float]) -> float:
        """
        Calculate confidence in the risk assessment.
        
        Returns:
            Confidence score (0-1)
        """
        if not risk_scores:
            return 0.5

        # More agents = higher confidence
        num_agents = len(risk_scores)
        base_confidence = min(num_agents / 6, 1.0)  # Max 6 agents

        # Consistency of scores = higher confidence
        scores = list(risk_scores.values())
        if len(scores) > 1:
            avg_score = sum(scores) / len(scores)
            variance = sum((s - avg_score) ** 2 for s in scores) / len(scores)
            consistency = 1.0 - (variance / 2500)  # Normalize variance
            consistency = max(0.0, min(consistency, 1.0))
        else:
            consistency = 0.5

        confidence = (base_confidence * 0.6) + (consistency * 0.4)
        return round(confidence, 2)

    @staticmethod
    def determine_priority(overall_risk_score: float) -> str:
        """
        Determine priority level based on risk score.
        
        Returns:
            Priority level (low, medium, high, critical)
        """
        if overall_risk_score < 25:
            return "low"
        elif overall_risk_score < 50:
            return "medium"
        elif overall_risk_score < 75:
            return "high"
        else:
            return "critical"

    @staticmethod
    def determine_risk_level(overall_risk_score: float) -> str:
        """
        Determine risk level based on score.
        
        Returns:
            Risk level (low, medium, high, critical)
        """
        return RiskAgent.determine_priority(overall_risk_score)

    @staticmethod
    def generate_risk_summary(
        overall_risk_score: float,
        confidence_score: float,
        priority: str,
        risk_scores: Dict[str, float]
    ) -> str:
        """
        Generate a summary of the risk assessment.
        
        Returns:
            Risk summary text
        """
        summary = f"Overall Risk Score: {overall_risk_score:.1f}/100 ({priority.upper()}). "
        summary += f"Confidence: {confidence_score*100:.0f}%. "

        # Identify highest risk areas
        if risk_scores:
            highest_risk_agent = max(risk_scores, key=risk_scores.get)
            highest_risk_score = risk_scores[highest_risk_agent]
            summary += f"Highest risk area: {highest_risk_agent} ({highest_risk_score:.1f}). "

        summary += "Review recommendations carefully."

        return summary

    @staticmethod
    async def process(state: AgentState) -> AgentState:
        """
        Process risk assessment.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated agent state with risk assessment
        """
        try:
            state.add_log("RiskAgent: Starting risk assessment")

            # Aggregate risk scores
            overall_risk_score = RiskAgent.aggregate_risk_scores(state.risk_scores)
            confidence_score = RiskAgent.calculate_confidence_score(state.risk_scores)
            priority = RiskAgent.determine_priority(overall_risk_score)
            risk_level = RiskAgent.determine_risk_level(overall_risk_score)

            # Generate summary
            risk_summary = RiskAgent.generate_risk_summary(
                overall_risk_score,
                confidence_score,
                priority,
                state.risk_scores
            )

            # Update state
            state.overall_risk_score = overall_risk_score
            state.confidence_score = confidence_score
            state.priority = priority

            state.add_log(f"RiskAgent: Assessment complete - Overall risk: {overall_risk_score:.1f}, Confidence: {confidence_score:.2f}, Priority: {priority}")

            return state

        except Exception as e:
            logger.error(f"Risk agent error: {str(e)}")
            state.add_error(f"Risk assessment error: {str(e)}")
            return state
