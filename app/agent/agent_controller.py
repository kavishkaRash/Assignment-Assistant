import time
import uuid

from datetime import datetime, timezone
from typing import Any

from app.agent.intent_detector import IntentDetector
from app.agent.task_planner import TaskPlanner
from app.agent.tool_registry import ToolRegistry
from app.agent.tool_executor import ToolExecutor
from app.agent.knowledge_tools import KnowledgeSearchTool


class AgentController:
    """
    Main controller responsible for coordinating AI Agent operations.
    Includes execution tracking and error handling.
    """

    KNOWLEDGE_INTENTS = {
        "assignment_requirements",
        "knowledge_question",
        "assignment_support"
    }

    def __init__(self):
        self.intent_detector = IntentDetector()
        self.task_planner = TaskPlanner()

        self.tool_registry = ToolRegistry()
        self.tool_executor = ToolExecutor(self.tool_registry)

        self.knowledge_tool = KnowledgeSearchTool()

        self.register_tool(
            name="knowledge_search",
            description=(
                "Search assignment briefs, lecture notes and "
                "reference books in the local knowledge base."
            ),
            function=self.knowledge_tool.search,
            read_only=True
        )

    def register_tool(
        self,
        name: str,
        description: str,
        function,
        read_only: bool = True
    ) -> None:

        self.tool_registry.register(
            name=name,
            description=description,
            function=function,
            read_only=read_only
        )

    def select_tools(self, intent: str) -> list[str]:

        selected_tools = []

        if intent in self.KNOWLEDGE_INTENTS:
            if self.tool_registry.is_registered("knowledge_search"):
                selected_tools.append("knowledge_search")

        return selected_tools

    def update_step(
        self,
        plan: dict[str, Any],
        step_number: int,
        status: str,
        error: str | None = None
    ) -> None:

        for step in plan["steps"]:
            if step["step"] == step_number:
                step["status"] = status

                if error:
                    step["error"] = error

                break

    def process_message(
    self,
    message: str,
    search_query: str | None = None
    ) -> dict[str, Any]:
        
        """
        Detect intent, create a plan, execute tools
        and track the complete tool execution process.
        """

        execution_id = str(uuid.uuid4())
        started_at = datetime.now(timezone.utc).isoformat()
        start_time = time.perf_counter()

        if not isinstance(message, str) or not message.strip():
            return {
                "success": False,
                "execution_id": execution_id,
                "message": "Please provide a valid message.",
                "intent": None,
                "plan": None,
                "available_tools": [],
                "selected_tools": [],
                "execution_results": [],
                "execution_summary": {
                    "status": "failed",
                    "error": "Invalid message."
                },
                "status": "failed"
            }

        # Step 1: Detect intent using conversation context.
        contextual_query = search_query or message
        intent_data = self.intent_detector.detect(contextual_query)
        intent = intent_data["intent"]

        # Step 2: Create execution plan.
        plan = self.task_planner.create_plan(
            message=message,
            intent_data=intent_data
        )

        self.update_step(plan, 1, "completed")
        self.update_step(plan, 2, "completed")

        # Step 3: Select appropriate tools.
        selected_tools = self.select_tools(intent)

        if selected_tools:
            self.update_step(plan, 3, "completed")
        else:
            self.update_step(plan, 3, "not_required")

        # Step 4: Execute selected tools.
        execution_results = []

        if not selected_tools:
            self.update_step(plan, 4, "not_required")    

        for tool_name in selected_tools:

            arguments = {
                 "query": contextual_query,
                 "limit": 8
            }

            execution = self.tool_executor.execute(
                tool_name=tool_name,
                arguments=arguments
            )

            execution_results.append(execution)

            if execution["success"]:
                self.update_step(plan, 4, "completed")
            else:
                self.update_step(
                    plan,
                    4,
                    "failed",
                    execution.get("error")
                )

        # Step 5: Determine execution status.
        if not selected_tools:
            status = "awaiting_response"

        elif all(item["success"] for item in execution_results):
            status = "completed"

        elif any(item["success"] for item in execution_results):
            status = "partially_completed"

        else:
            status = "failed"

        if selected_tools and status == "completed":
            self.update_step(plan, 5, "completed")

        elif status == "failed":
            self.update_step(plan, 5, "failed")

        else:
            self.update_step(plan, 5, "pending")

         # Synchronize the task plan with the execution status.
        plan["status"] = status

        # Step 6: Generate execution summary.
        completed_at = datetime.now(timezone.utc).isoformat()
        duration = round(time.perf_counter() - start_time, 4)

        successful_tools = sum(
            1 for item in execution_results if item["success"]
        )

        failed_tools = sum(
            1 for item in execution_results if not item["success"]
        )

        execution_summary = {
            "execution_id": execution_id,
            "status": status,
            "started_at": started_at,
            "completed_at": completed_at,
            "duration_seconds": duration,
            "total_tools": len(execution_results),
            "successful_tools": successful_tools,
            "failed_tools": failed_tools,
            "errors": [
                item["error"]
                for item in execution_results
                if item["error"]
            ]
        }

        return {
            "success": True,
            "execution_id": execution_id,
            "message": "Agent processed the request.",
            "intent": intent_data,
            "plan": plan,
            "available_tools": self.tool_registry.get_available_tools(),
            "selected_tools": selected_tools,
            "execution_results": execution_results,
            "execution_summary": execution_summary,
            "status": status
        }

    def execute_tool(
        self,
        tool_name: str,
        arguments: dict[str, Any] | None = None,
        allow_write: bool = False
    ) -> dict[str, Any]:

        return self.tool_executor.execute(
            tool_name=tool_name,
            arguments=arguments,
            allow_write=allow_write
        )