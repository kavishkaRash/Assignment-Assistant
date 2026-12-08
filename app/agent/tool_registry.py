from typing import Callable, Any


class ToolRegistry:
    """
    Maintains a safe registry of available AI Agent tools.

    Only explicitly registered tools can be executed.
    """

    def __init__(self):
        self._tools: dict[str, dict[str, Any]] = {}

    def register(
        self,
        name: str,
        description: str,
        function: Callable,
        read_only: bool = True
    ) -> None:
        """
        Register an approved tool.
        """

        if not name or not name.strip():
            raise ValueError("Tool name cannot be empty.")

        if not callable(function):
            raise ValueError("Tool function must be callable.")

        if name in self._tools:
            raise ValueError(f"Tool '{name}' is already registered.")

        self._tools[name] = {
            "name": name,
            "description": description,
            "function": function,
            "read_only": read_only
        }

    def get_tool(self, name: str) -> dict[str, Any] | None:
        """
        Retrieve a registered tool.
        """

        return self._tools.get(name)

    def get_available_tools(self) -> list[dict[str, Any]]:
        """
        Return registered tools without exposing their functions.
        """

        return [
            {
                "name": tool["name"],
                "description": tool["description"],
                "read_only": tool["read_only"]
            }
            for tool in self._tools.values()
        ]

    def is_registered(self, name: str) -> bool:
        """
        Check whether a tool is registered.
        """

        return name in self._tools

    def get_tool_function(self, name: str) -> Callable:
        """
        Return the function of an approved tool.
        """

        tool = self.get_tool(name)

        if tool is None:
            raise ValueError(f"Tool '{name}' is not registered.")

        return tool["function"]

    def remove_tool(self, name: str) -> bool:
        """
        Remove a registered tool.
        """

        if name not in self._tools:
            return False

        del self._tools[name]
        return True