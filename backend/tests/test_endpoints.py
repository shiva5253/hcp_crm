import pytest
from unittest.mock import patch
from app.schemas import FormState

def test_health_check(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_chat_empty_message(client):
    response = client.post("/api/chat", json={
        "message": "   ",
        "session_id": "test_session",
        "form_state": {}
    })
    assert response.status_code == 422

@patch("app.main.run_agent")
def test_chat_success(mock_run_agent, client):
    # Mock the agent return value: (reply, form_state_dict, tools_called)
    mock_run_agent.return_value = (
        "I've updated the form.",
        {"hcp_name": "Dr. AI", "date": "", "product": "", "sentiment": "", "brochures_shared": False, "transcript": ""},
        ["log_interaction"]
    )
    
    response = client.post("/api/chat", json={
        "message": "Met Dr. AI",
        "session_id": "test_session",
        "form_state": {}
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["reply"] == "I've updated the form."
    assert data["form_state"]["hcp_name"] == "Dr. AI"
    assert "log_interaction" in data["tools_called"]

def test_rate_limiter(client):
    # Send 11 requests in quick succession (limit is 10/min)
    for _ in range(10):
        # We patch so we don't actually hit LLM
        with patch("app.main.run_agent") as mock_run:
            mock_run.return_value = ("ok", {}, [])
            res = client.post("/api/chat", json={"message": "hi", "session_id": "rate_limit_test", "form_state": {}})
            assert res.status_code == 200
            
    # 11th should fail
    res = client.post("/api/chat", json={"message": "hi", "session_id": "rate_limit_test", "form_state": {}})
    assert res.status_code == 429
