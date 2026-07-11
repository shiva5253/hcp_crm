import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.schemas import FormState

@pytest.fixture
def empty_form_state():
    return FormState().model_dump()

@pytest.fixture
def filled_form_state():
    return FormState(
        hcp_name="Dr. Smith",
        date="2023-10-25",
        product="CardioFlow",
        sentiment="positive",
        brochures_shared=True,
        transcript=""
    ).model_dump()

@pytest.fixture
def client():
    return TestClient(app)
