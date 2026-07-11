import os
from typing import Dict, Any, Tuple, List
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode

from app.agent.state import AgentState
from app.agent.prompts import SYSTEM_PROMPT
from app.agent.tools import create_tools
from app.config import get_settings

def create_agent_graph(form_state: Dict[str, Any]):
    """
    Creates and compiles the LangGraph agent graph, bound to the specific form_state.
    """
    settings = get_settings()
    
    # 1. Create tools bound to the current form_state
    tools = create_tools(form_state)
    
    # 2. Setup LLM with fallbacks
    api_key = settings.GROQ_API_KEY.get_secret_value()
    primary_llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0, api_key=api_key)
    fallback_llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0, api_key=api_key)
    llm = primary_llm.with_fallbacks([fallback_llm])
    
    llm_with_tools = llm.bind_tools(tools)

    # 3. Define Nodes
    def agent_node(state: AgentState):
        """Invoke the LLM."""
        messages = state["messages"]
        # Ensure system prompt is present
        if not messages or not isinstance(messages[0], SystemMessage):
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages
            
        response = llm_with_tools.invoke(messages)
        return {"messages": [response]}
        
    tool_node = ToolNode(tools)

    # 4. Define Routing Edge
    def should_continue(state: AgentState) -> str:
        messages = state["messages"]
        last_message = messages[-1]
        
        if isinstance(last_message, AIMessage) and last_message.tool_calls:
            return "tools"
        return END

    # 5. Build Graph
    builder = StateGraph(AgentState)
    builder.add_node("agent", agent_node)
    builder.add_node("tools", tool_node)
    
    builder.add_edge(START, "agent")
    builder.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
    builder.add_edge("tools", "agent")
    
    return builder.compile()

def run_agent(message: str, form_state: Dict[str, Any], history: List[Any]) -> Tuple[str, Dict[str, Any], List[str]]:
    """
    Executes a single turn of the agent conversation.
    """
    # Create graph specific to this form state
    graph = create_agent_graph(form_state)
    
    # Trim history to stay within context window limits (e.g. last 10 messages)
    # Plus ensure we include the new user message
    trimmed_history = history[-10:] if len(history) > 10 else history
    messages = trimmed_history + [HumanMessage(content=message)]
    
    # Run graph
    result = graph.invoke({
        "messages": messages,
        "form_state": form_state
    })
    
    # Extract results
    final_messages = result["messages"]
    last_message = final_messages[-1]
    
    # Find any tools called during this run
    tools_called = []
    for msg in final_messages:
        if isinstance(msg, AIMessage) and msg.tool_calls:
            for tc in msg.tool_calls:
                tools_called.append(tc["name"])
                
    reply = last_message.content if isinstance(last_message, AIMessage) else ""
    if not reply and tools_called:
        reply = "I've updated the form based on your input."
        
    return reply, form_state, list(set(tools_called))
