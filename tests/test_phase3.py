import pytest

from app.agent.agent_controller import AgentController
from app.agent.intent_detector import IntentDetector
from app.agent.task_planner import TaskPlanner
from app.agent.tool_registry import ToolRegistry
from app.agent.tool_executor import ToolExecutor


# 1. Intent Detection
def test_assignment_requirements_intent():
    detector = IntentDetector()
    result = detector.detect(
        "What are the Unit 16 submission requirements?"
    )
    assert result["intent"] == "assignment_requirements"


def test_knowledge_question_intent():
    detector = IntentDetector()
    result = detector.detect("What is cybersecurity?")
    assert result["intent"] == "knowledge_question"


# 2. Task Planning
def test_task_planner():
    planner = TaskPlanner()
    intent = {
        "intent": "assignment_requirements",
        "confidence": 0.95
    }

    result = planner.create_plan(
        "Find Unit 16 requirements",
        intent
    )

    assert result["status"] == "planned"
    assert result["total_steps"] > 0
    assert len(result["steps"]) == result["total_steps"]


# 3. Tool Registry
def test_tool_registration():
    registry = ToolRegistry()

    registry.register(
        "test_tool",
        "Testing tool",
        lambda: "success"
    )

    assert registry.is_registered("test_tool")


# 4. Successful Tool Execution
def test_successful_tool_execution():
    registry = ToolRegistry()
    registry.register(
        "test_tool",
        "Testing tool",
        lambda: "success"
    )

    executor = ToolExecutor(registry)
    result = executor.execute("test_tool")

    assert result["success"] is True
    assert result["result"] == "success"


# 5. Unknown Tool Protection
def test_unknown_tool():
    registry = ToolRegistry()
    executor = ToolExecutor(registry)

    result = executor.execute("unknown_tool")

    assert result["success"] is False
    assert "not registered" in result["error"]


# 6. Write Authorization
def test_write_protection():
    registry = ToolRegistry()

    registry.register(
        "write_tool",
        "Write operation",
        lambda: "executed",
        read_only=False
    )

    executor = ToolExecutor(registry)
    result = executor.execute("write_tool")

    assert result["success"] is False
    assert "authorization" in result["error"]


# 7. Tool Runtime Error
def test_tool_runtime_error():
    registry = ToolRegistry()

    def failing_tool():
        raise ValueError("Test failure")

    registry.register(
        "failing_tool",
        "Failure test",
        failing_tool
    )

    executor = ToolExecutor(registry)
    result = executor.execute("failing_tool")

    assert result["success"] is False
    assert result["error"] == "Tool execution failed due to an internal error."


# 8. Agent Execution Tracking
def test_agent_execution_tracking():
    agent = AgentController()

    result = agent.process_message(
        "What are the Unit 16 research proposal submission requirements?"
    )

    assert result["success"] is True
    assert result["execution_id"]
    assert result["status"] == "completed"

    summary = result["execution_summary"]

    assert summary["total_tools"] == 1
    assert summary["successful_tools"] == 1
    assert summary["failed_tools"] == 0
    assert summary["duration_seconds"] >= 0


# 9. Task Step Tracking
def test_task_step_tracking():
    agent = AgentController()

    result = agent.process_message(
        "What are the Unit 16 research proposal submission requirements?"
    )

    steps = result["plan"]["steps"]

    assert len(steps) == 5
    assert all(step["status"] == "completed" for step in steps)


# 10. Invalid Message
def test_invalid_message():
    agent = AgentController()

    result = agent.process_message("")

    assert result["success"] is False
    assert result["status"] == "failed"


def test_agent_failed_tool_execution():
    agent = AgentController()

    agent.tool_registry.remove_tool("knowledge_search")

    def failing_search(query, limit=8):
        raise ValueError("Simulated tool failure")

    agent.register_tool(
        name="knowledge_search",
        description="Failing knowledge search",
        function=failing_search,
        read_only=True
    )

    result = agent.process_message(
        "What are the Unit 16 submission requirements?"
    )

    assert result["success"] is True
    assert result["status"] == "failed"
    assert result["plan"]["status"] == "failed"
    assert result["execution_summary"]["failed_tools"] == 1

def test_assignment_unit_intent_detection():
    detector = IntentDetector()

    requirements = detector.detect(
        "What are the Unit 17 requirements?"
    )

    support = detector.detect(
        "Explain Unit 16 research methodology"
    )

    assert requirements["intent"] == "assignment_requirements"
    assert support["intent"] == "assignment_support"

def test_general_question_with_unit_reference():
    detector = IntentDetector()

    result = detector.detect(
        "I am studying Unit 16 today."
    )

    assert result["intent"] == "general_question"
def test_invalid_tool_arguments():
    registry = ToolRegistry()

    registry.register(
        "test_tool",
        "Testing tool",
        lambda: "success"
    )

    executor = ToolExecutor(registry)

    result = executor.execute(
        "test_tool",
        arguments="invalid"
    )

    assert result["success"] is False
    assert result["result"] is None
    assert result["error"] == (
        "Tool arguments must be provided as a dictionary."
    )


def test_tool_registry_rejects_invalid_function():
    registry = ToolRegistry()

    with pytest.raises(ValueError, match="Tool function must be callable"):
        registry.register(
            "invalid_tool",
            "Invalid tool",
            "not_a_function"
        )

def test_tool_registry_rejects_duplicate_tools():
    registry = ToolRegistry()

    registry.register(
        "test_tool",
        "First tool",
        lambda: "first"
    )

    with pytest.raises(ValueError, match="already registered"):
        registry.register(
            "test_tool",
            "Duplicate tool",
            lambda: "second"
        )


def test_tool_execution_failure_is_logged(caplog):
    import logging

    registry = ToolRegistry()

    def failing_tool():
        raise ValueError("Simulated internal failure")

    registry.register(
        "failing_tool",
        "A tool that fails",
        failing_tool
    )

    executor = ToolExecutor(registry)

    with caplog.at_level(logging.ERROR):
        result = executor.execute("failing_tool")

    assert result["success"] is False
    assert result["error"] == (
        "Tool execution failed due to an internal error."
    )

    assert "Tool 'failing_tool' execution failed." in caplog.text
    assert "Simulated internal failure" in caplog.text