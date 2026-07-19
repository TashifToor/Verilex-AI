"""LangGraph workflow for multi-agent analysis orchestration."""

import logging
from datetime import datetime
from agents.state import AgentState
from agents.supervisor import SupervisorAgent
from agents.contract_agent import ContractAgent
from agents.scam_agent import ScamAgent
from agents.business_agent import BusinessAgent
from agents.document_agent import DocumentAgent
from agents.legal_agent import LegalAgent
from agents.risk_agent import RiskAgent

logger = logging.getLogger(__name__)


class AnalysisGraph:
    """
    LangGraph workflow orchestrating multi-agent analysis.
    
    Workflow:
    1. Supervisor - Intent detection and routing
    2. Parallel execution of specialized agents
    3. Risk aggregation
    4. Report generation
    """

    @staticmethod
    async def execute_analysis(
        user_id: str,
        document_id: str,
        document_content: str,
        analysis_type: str,
        user_query: str = None
    ) -> AgentState:
        """
        Execute the complete analysis workflow.
        
        Args:
            user_id: User ID
            document_id: Document ID
            document_content: Document content to analyze
            analysis_type: Type of analysis (contract, scam, business, document, legal)
            user_query: Optional user query
            
        Returns:
            Final agent state with all analysis results
        """
        # Initialize state
        state = AgentState(
            user_id=user_id,
            document_id=document_id,
            document_content=document_content,
            analysis_type=analysis_type,
            user_query=user_query,
        )

        try:
            logger.info(f"Starting analysis workflow for user {user_id}, document {document_id}")
            state.add_log("Analysis workflow started")

            # Step 1: Supervisor - Intent detection and routing
            state = await SupervisorAgent.process(state)
            if state.errors:
                logger.warning(f"Supervisor errors: {state.errors}")

            # Step 2: Execute specialized agents based on intent
            # Contract Intelligence
            if SupervisorAgent.should_route_to_agent(state.intent, "contract_agent"):
                state = await ContractAgent.process(state)

            # Scam Detection
            if SupervisorAgent.should_route_to_agent(state.intent, "scam_agent"):
                state = await ScamAgent.process(state)

            # Business Verification
            if SupervisorAgent.should_route_to_agent(state.intent, "business_agent"):
                state = await BusinessAgent.process(state)

            # Document Intelligence
            if SupervisorAgent.should_route_to_agent(state.intent, "document_agent"):
                state = await DocumentAgent.process(state)

            # Legal Research
            if SupervisorAgent.should_route_to_agent(state.intent, "legal_agent"):
                state = await LegalAgent.process(state)

            # Step 3: Risk Assessment
            state = await RiskAgent.process(state)

            # Step 4: Generate final report
            state = AnalysisGraph._generate_report(state)

            # Mark completion
            state.processing_end_time = datetime.utcnow()
            state.add_log(f"Analysis workflow completed - Total time: {state.get_processing_time_ms()}ms")

            logger.info(f"Analysis completed for user {user_id}, document {document_id}")

            return state

        except Exception as e:
            logger.error(f"Analysis workflow error: {str(e)}")
            state.add_error(f"Workflow error: {str(e)}")
            state.processing_end_time = datetime.utcnow()
            return state

    @staticmethod
    def _generate_report(state: AgentState) -> AgentState:
        """
        Generate final report from analysis results.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state with report data
        """
        report_data = {
            "analysis_type": state.analysis_type,
            "intent": state.intent,
            "overall_risk_score": state.overall_risk_score,
            "confidence_score": state.confidence_score,
            "priority": state.priority,
        }

        # Add analysis results
        if state.contract_analysis:
            report_data["contract_analysis"] = state.contract_analysis

        if state.scam_detection:
            report_data["scam_detection"] = state.scam_detection

        if state.business_verification:
            report_data["business_verification"] = state.business_verification

        if state.document_intelligence:
            report_data["document_intelligence"] = state.document_intelligence

        if state.legal_research:
            report_data["legal_research"] = state.legal_research

        # Generate recommendations
        recommendations = AnalysisGraph._generate_recommendations(state)
        report_data["recommendations"] = recommendations

        state.report_data = report_data
        state.recommendations = recommendations

        return state

    @staticmethod
    def _generate_recommendations(state: AgentState) -> list[str]:
        """
        Generate recommendations based on analysis results.
        
        Args:
            state: Current agent state
            
        Returns:
            List of recommendations
        """
        recommendations = []

        # Contract recommendations
        if state.contract_analysis:
            if state.contract_analysis.get("risk_level") in ["high", "critical"]:
                recommendations.append("Review contract with a legal professional before signing")
            if state.contract_analysis.get("missing_clauses"):
                recommendations.append("Request additions for missing critical clauses")

        # Scam recommendations
        if state.scam_detection:
            if state.scam_detection.get("scam_probability", 0) > 50:
                recommendations.append("Exercise caution - potential scam indicators detected")
            if state.scam_detection.get("suspicious_urls"):
                recommendations.append("Do not click on suspicious links")

        # Business recommendations
        if state.business_verification:
            if state.business_verification.get("verification_status") in ["suspicious", "blocked"]:
                recommendations.append("Verify business legitimacy through independent sources")

        # Legal recommendations
        if state.legal_research:
            recommendations.append("Consult with a qualified attorney for legal guidance")

        # General recommendations
        if state.overall_risk_score > 75:
            recommendations.append("HIGH RISK: Proceed with extreme caution")
        elif state.overall_risk_score > 50:
            recommendations.append("MEDIUM RISK: Review all details carefully")

        return recommendations

    @staticmethod
    def get_agent_execution_summary(state: AgentState) -> dict:
        """
        Get summary of agent execution.
        
        Returns:
            Execution summary
        """
        return {
            "total_time_ms": state.get_processing_time_ms(),
            "agents_executed": len([a for a in state.risk_scores if state.risk_scores[a] is not None]),
            "total_agents": 6,
            "errors_count": len(state.errors),
            "log_entries": len(state.agent_execution_log),
        }
