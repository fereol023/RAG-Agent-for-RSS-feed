from pydantic import BaseModel
from typing import Optional
from typing_extensions import List, TypedDict
from langchain_core.documents import Document

# Define state for application
class State(TypedDict):
    question: str
    context: List[Document]
    answer: str

class UnifiedLogDetailsM(BaseModel):
    function_name: Optional[str]
    severity: Optional[str]
    status: Optional[str]
    message: Optional[str]
    duration_ms: Optional[int] # default -1, si pas de duration
    module: Optional[str]
    source: Optional[str] # flag pour dire si le log provient du decorateur est deja formatté

class UnifiedLogM(BaseModel):
    app_name: Optional[str] # est le nom du logger 
    timestamp: Optional[str]
    correlation_id: Optional[str]
    details: Optional[UnifiedLogDetailsM]
            