import os
from typing import Dict, List
from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError

from app.schemas import ChatRequest, ChatResponse, FormState
from app.rate_limiter import rate_limiter
from app.agent.graph import run_agent
from app.config import get_settings

app = FastAPI(title="HCP Interaction Logger API")

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory session store for conversation history
# Format: session_id -> list of LangChain message objects
session_history: Dict[str, List] = {}

@app.get("/api/health")
def health_check():
    return {"status": "healthy"}

@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    # 1. Input Validation (handled mostly by Pydantic on ChatRequest)
    if not request.message or not request.message.strip():
        raise HTTPException(status_code=422, detail="Message cannot be empty")
        
    # 2. Rate Limiting
    rate_limiter.check_rate_limit(request.session_id)
    
    # 3. Fetch history
    history = session_history.get(request.session_id, [])
    
    # 4. Prepare state
    form_state_dict = request.form_state.model_dump()
    
    try:
        # 5. Run agent
        reply, updated_state_dict, tools_called = run_agent(
            message=request.message,
            form_state=form_state_dict,
            history=history
        )
        
        # 6. Update history
        # We simplify history tracking by just storing the strings as human/ai messages 
        # in the next iteration for LangChain
        from langchain_core.messages import HumanMessage, AIMessage
        history.append(HumanMessage(content=request.message))
        history.append(AIMessage(content=reply))
        session_history[request.session_id] = history
        
        # 7. Return response
        return ChatResponse(
            reply=reply,
            form_state=FormState(**updated_state_dict),
            tools_called=tools_called
        )
        
    except Exception as e:
        # Global exception handler for agent execution errors
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
