import pytest
from datetime import datetime
from app.agent.tools import create_tools
import json

def test_log_interaction_full_extraction(empty_form_state):
    tools = create_tools(empty_form_state)
    log_interaction = tools[0]
    
    res = log_interaction.invoke({
        "hcp_name": "Dr. Smith",
        "date": "2023-10-25",
        "product": "CardioFlow",
        "sentiment": "positive",
        "brochures_shared": True
    })
    
    assert "hcp_name" in res
    assert empty_form_state["hcp_name"] == "Dr. Smith"
    assert empty_form_state["date"] == "2023-10-25"
    assert empty_form_state["product"] == "CardioFlow"
    assert empty_form_state["sentiment"] == "positive"
    assert empty_form_state["brochures_shared"] is True

def test_log_interaction_partial_extraction(empty_form_state):
    tools = create_tools(empty_form_state)
    log_interaction = tools[0]
    
    empty_form_state["product"] = "NeuroCalm" # should not be overwritten
    
    res = log_interaction.invoke({
        "hcp_name": "Dr. Jones",
        "sentiment": "negative",
    })
    
    assert empty_form_state["hcp_name"] == "Dr. Jones"
    assert empty_form_state["sentiment"] == "negative"
    assert empty_form_state["product"] == "NeuroCalm" # unmodified

def test_log_interaction_relative_date(empty_form_state):
    tools = create_tools(empty_form_state)
    log_interaction = tools[0]
    
    log_interaction.invoke({"date": "today"})
    today_iso = datetime.now().date().isoformat()
    assert empty_form_state["date"] == today_iso

def test_edit_interaction_valid(empty_form_state):
    tools = create_tools(empty_form_state)
    edit_interaction = tools[1]
    
    res = edit_interaction.invoke({"field_name": "product", "new_value": "NeuroCalm"})
    assert "Successfully updated" in res
    assert empty_form_state["product"] == "NeuroCalm"

def test_edit_interaction_invalid_field(empty_form_state):
    tools = create_tools(empty_form_state)
    edit_interaction = tools[1]
    
    res = edit_interaction.invoke({"field_name": "invalid_field", "new_value": "test"})
    assert "Error" in res
    assert "not a valid field" in res

def test_edit_interaction_invalid_sentiment(empty_form_state):
    tools = create_tools(empty_form_state)
    edit_interaction = tools[1]
    
    res = edit_interaction.invoke({"field_name": "sentiment", "new_value": "angry"})
    assert "Error" in res
    assert "Invalid sentiment" in res

def test_reset_form(filled_form_state):
    tools = create_tools(filled_form_state)
    reset_form = tools[2]
    
    res = reset_form.invoke({})
    assert "reset to defaults" in res
    assert filled_form_state["hcp_name"] == ""
    assert filled_form_state["date"] == ""
    assert filled_form_state["brochures_shared"] is False

def test_validate_interaction_pass(filled_form_state):
    filled_form_state["date"] = "2020-01-01" # ensure past date
    tools = create_tools(filled_form_state)
    validate_interaction = tools[3]
    
    res = validate_interaction.invoke({})
    issues = json.loads(res)
    for issue in issues:
        assert issue["status"] == "pass"

def test_validate_interaction_fail_empty(empty_form_state):
    tools = create_tools(empty_form_state)
    validate_interaction = tools[3]
    
    res = validate_interaction.invoke({})
    issues = json.loads(res)
    failures = [i for i in issues if i["status"] == "fail"]
    assert len(failures) >= 3 # name, product, date

def test_summarize_interaction(filled_form_state):
    tools = create_tools(filled_form_state)
    summarize_interaction = tools[4]
    
    res = summarize_interaction.invoke({})
    assert "Dr. Smith" in res
    assert "CardioFlow" in res
    assert "positive" in res
    assert filled_form_state["transcript"] == res
