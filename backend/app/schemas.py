from typing import List, Optional
from pydantic import BaseModel, Field

class FormState(BaseModel):
    """Represents the current state of the interaction form."""
    hcp_name: str = ""
    date: str = ""
    product: str = ""
    sentiment: str = ""
    brochures_shared: bool = False
    transcript: str = ""

class ChatRequest(BaseModel):
    """Incoming request for the /api/chat endpoint."""
    message: str = Field(..., min_length=1, description="The user's chat message")
    session_id: str = Field(..., description="Unique identifier for the session")
    form_state: FormState = Field(default_factory=FormState, description="Current state of the form")

class ChatResponse(BaseModel):
    """Response from the /api/chat endpoint."""
    reply: str = Field(..., description="The AI agent's natural language reply")
    form_state: FormState = Field(..., description="The updated state of the form")
    tools_called: List[str] = Field(default_factory=list, description="List of tools invoked during this turn")

class ValidationIssue(BaseModel):
    """Represents a validation check result for a single field."""
    field: str
    status: str = Field(..., description="'pass' or 'fail'")
    message: str
