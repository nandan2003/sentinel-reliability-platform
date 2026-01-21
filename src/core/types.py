from typing import TypedDict, List, Optional

class AgentState(TypedDict):
    """The State Dictionary for the LangGraph Workflow."""
    container_name: str
    target_url: str
    error_logs: str
    diagnosis: str
    plan: str
    patch_code: str
    retry_count: int
    status: str  # 'HEALTHY', 'CRITICAL', 'FIXED'
