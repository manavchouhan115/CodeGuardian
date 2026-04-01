from typing import TypedDict, Annotated, List
import operator
from langchain_core.messages import BaseMessage

class CodeGuardianState(TypedDict):
    repo_url: str
    repo_path: str
    analysis_results: str
    plan: str
    current_iteration: int
    is_fixed: bool
    messages: Annotated[List[BaseMessage], operator.add]
