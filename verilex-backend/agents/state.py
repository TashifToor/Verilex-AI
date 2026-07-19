"""Agent state management for LangGraph."""

from typing import Optional, Any, Dict, List
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class AgentState:
    """State object passed between agents in the graph."""

    # Input
    user_id: str
    document_id: str
    document_content: str
    analysis_type: str  # contract, scam, business, document, legal
    user_query: Optional[str] = None

    # Processing
    intent: Optional[str] = None
    extracted_data: Dict[str, Any] = field(default_factory=dict)
    
    # Agent Results
    contract_analysis: Optional[Dict[str, Any]] = None
    scam_detection: Optional[Dict[str, Any]] = None
    business_verification: Optional[Dict[str, Any]] = None
    document_intelligence: Optional[Dict[str, Any]] = None
    legal_research: Optional[Dict[str, Any]] = None
    
    # Risk Assessment
    risk_scores: Dict[str, float] = field(default_factory=dict)
    overall_risk_score: float = 50.0
    confidence_score: float = 0.7
    priority: Optional[str] = None
    
    # Final Report
    report_data: Optional[Dict[str, Any]] = None
    recommendations: List[str] = field(default_factory=list)
    
    # Metadata
    processing_start_time: datetime = field(default_factory=datetime.utcnow)
    processing_end_time: Optional[datetime] = None
    agent_execution_log: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

    def add_log(self, message: str):
        """Add a log message."""
        timestamp = datetime.utcnow().isoformat()
        self.agent_execution_log.append(f"[{timestamp}] {message}")

    def add_error(self, error: str):
        """Add an error message."""
        self.errors.append(error)
        self.add_log(f"ERROR: {error}")

    def get_processing_time_ms(self) -> int:
        """Get processing time in milliseconds."""
        if self.processing_end_time:
            delta = self.processing_end_time - self.processing_start_time
            return int(delta.total_seconds() * 1000)
        return 0

    def to_dict(self) -> Dict[str, Any]:
        """Convert state to dictionary."""
        return {
            "user_id": self.user_id,
            "document_id": self.document_id,
            "analysis_type": self.analysis_type,
            "intent": self.intent,
            "extracted_data": self.extracted_data,
            "contract_analysis": self.contract_analysis,
            "scam_detection": self.scam_detection,
            "business_verification": self.business_verification,
            "document_intelligence": self.document_intelligence,
            "legal_research": self.legal_research,
            "risk_scores": self.risk_scores,
            "overall_risk_score": self.overall_risk_score,
            "confidence_score": self.confidence_score,
            "priority": self.priority,
            "report_data": self.report_data,
            "recommendations": self.recommendations,
            "agent_execution_log": self.agent_execution_log,
            "errors": self.errors,
            "processing_time_ms": self.get_processing_time_ms(),
        }
