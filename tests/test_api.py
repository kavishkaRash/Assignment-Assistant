from fastapi.testclient import TestClient
from app.api import main as api_main
from app.api.main import app


client = TestClient(app)


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == (
        "Assignment Assistant API is running!"
    )


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["ai_model"] == "qwen3:4b"


def test_chat_rejects_empty_message():
    response = client.post(
        "/chat",
        json={"message": "   "}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Please provide a question."


def test_agent_rejects_empty_message():
    response = client.post(
        "/agent",
        json={"message": "   "}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Please provide a valid message."
    )


def test_chat_requires_message():
    response = client.post("/chat", json={})

    assert response.status_code == 422


def test_agent_requires_message():
    response = client.post("/agent", json={})

    assert response.status_code == 422

def test_chat_success(monkeypatch):
    mock_evidence = [
        {
            "original_file_name": "Unit-16-Brief.pdf",
            "source_type": "lecture_note",
            "unit": "Unit-16",
            "location": "Section 1",
            "section_id": 1,
            "content": "Research methodology."
        }
    ]

    monkeypatch.setattr(
        api_main.retriever,
        "search",
        lambda **kwargs: mock_evidence
    )

    monkeypatch.setattr(
        api_main.context_builder,
        "get_selected_results",
        lambda results: results
    )

    monkeypatch.setattr(
        api_main,
        "validate_evidence",
        lambda results: (True, "Evidence found.")
    )

    monkeypatch.setattr(
        api_main.context_builder,
        "build_context",
        lambda results: "Research methodology evidence."
    )

    monkeypatch.setattr(
        api_main.ai_client,
        "generate",
        lambda **kwargs: "Research methodology is the process of conducting research."
    )

    response = client.post(
        "/chat",
        json={"message": "Explain research methodology"}
    )

    assert response.status_code == 200
    assert "Research methodology" in response.json()["response"]
    assert len(response.json()["sources"]) == 1

def test_agent_success(monkeypatch):

    mock_agent_result = {
        "success": True,
        "execution_id": "test-execution-001",
        "intent": "general_question",
        "plan": {
            "status": "completed",
            "steps": []
        },
        "available_tools": [],
        "selected_tools": [],
        "execution_results": [],
        "execution_summary": {
            "total_tools": 0,
            "successful_tools": 0,
            "failed_tools": 0
        },
        "status": "completed"
    }

    mock_evidence_validation = {
        "valid": False,
        "evidence_count": 0,
        "source_types": [],
        "message": "No evidence available.",
        "requirement_classifications": []
    }

    monkeypatch.setattr(
        api_main.conversation_memory,
        "create_session",
        lambda: "test-session-001"
    )

    monkeypatch.setattr(
        api_main.conversation_memory,
        "get_history",
        lambda *args, **kwargs: []
    )

    monkeypatch.setattr(
        api_main.conversation_memory,
        "add_message",
        lambda **kwargs: None
    )

    monkeypatch.setattr(
        api_main.conversation_memory,
        "get_session_info",
        lambda session_id: {"message_count": 2}
    )

    monkeypatch.setattr(
        api_main.agent_controller,
        "process_message",
        lambda **kwargs: mock_agent_result
    )

    monkeypatch.setattr(
        api_main.evidence_validator,
        "validate",
        lambda evidence: mock_evidence_validation
    )

    monkeypatch.setattr(
        api_main.ai_client,
        "generate",
        lambda **kwargs: "I can help you with your assignment."
    )

    response = client.post(
        "/agent",
        json={"message": "Help me with my assignment"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["response"] == (
        "I can help you with your assignment."
    )
    assert data["session_id"] == "test-session-001"
    assert data["intent"] == "general_question"
    assert data["status"] == "completed"
    assert data["response_status"] == "completed"