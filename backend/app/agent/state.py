from typing import Any, Dict
from typing_extensions import TypedDict
from langgraph.graph import MessagesState

class AgentState(MessagesState):
    """
    State for the LangGraph agent.
    Extends MessagesState (which provides 'messages') with form_state.
    """
    form_state: Dict[str, Any]
