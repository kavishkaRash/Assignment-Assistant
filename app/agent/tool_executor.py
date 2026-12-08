import logging
from typing import Any

from app.agent.tool_registry import ToolRegistry


logger = logging.getLogger(__name__)


class ToolExecutionError(Exception):
    """Raised when a tool cannot be executed safely."""


class ToolExecutor:
    """Executes registered tools with structured error handling."""

    def __init__(self, registry: ToolRegistry):
        self.registry = registry

    def execute(
        self,
        tool_name: str,
        arguments: dict[str, Any] | None = None,
        allow_write: bool = False
    ) -> dict[str, Any]:

        # Validate arguments.
        if arguments is None:
            arguments = {}

        if not isinstance(arguments, dict):
            logger.warning(
                "Tool execution rejected: invalid arguments for '%s'.",
                tool_name
            )
            return self._error(
                tool_name,
                "Tool arguments must be provided as a dictionary."
            )

        # Check tool registration.
        tool = self.registry.get_tool(tool_name)

        if tool is None:
            logger.warning(
                "Tool execution rejected: '%s' is not registered.",
                tool_name
            )
            return self._error(
                tool_name,
                f"Tool '{tool_name}' is not registered."
            )

        # Check write authorization.
        if not tool["read_only"] and not allow_write:
            logger.warning(
                "Tool execution rejected: write authorization required for '%s'.",
                tool_name
            )
            return self._error(
                tool_name,
                f"Tool '{tool_name}' requires write authorization."
            )

        # Execute tool safely.
        try:
            result = tool["function"](**arguments)

            logger.info(
                "Tool '%s' executed successfully.",
                tool_name
            )

            return {
                "success": True,
                "tool": tool_name,
                "result": result,
                "error": None
            }

        except Exception:
            logger.exception(
                "Tool '%s' execution failed.",
                tool_name
            )

            return self._error(
                tool_name,
                "Tool execution failed due to an internal error."
            )

    @staticmethod
    def _error(tool_name: str, message: str) -> dict[str, Any]:
        return {
            "success": False,
            "tool": tool_name,
            "result": None,
            "error": message
        }