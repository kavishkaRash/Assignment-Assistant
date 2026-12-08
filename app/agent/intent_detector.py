import re
from typing import Any


class IntentDetector:
    """
    Identifies the user's intention before the AI Agent
    decides which task or tool should be used.
    """

    INTENTS = {
        "assignment_requirements",
        "knowledge_question",
        "document_analysis",
        "task_planning",
        "assignment_support",
        "general_question"
    }

    def detect(self, message: str) -> dict[str, Any]:
        """
        Detect the user's intent from their message.
        """

        if not isinstance(message, str) or not message.strip():
            return {
                "intent": "general_question",
                "confidence": 0.0,
                "message": "Please provide a valid message."
            }

        text = message.lower().strip()

        # 1. Assignment requirements
        requirement_keywords = [
            "assignment requirements",
            "submission requirements",
            "assessment criteria",
            "learning outcomes",
            "deliverables",
            "word count",
            "submission deadline",
            "assignment brief",
            "unit 16 requirements",
            "unit 17 requirements",
            "unit 35 requirements",
            "unit 36 requirements"
        ]

        if any(keyword in text for keyword in requirement_keywords):
            return self._result(
                "assignment_requirements",
                0.95
            )

        # 2. Document analysis
        document_keywords = [
            "analyse this document",
            "analyze this document",
            "analyse this file",
            "analyze this file",
            "summarize this document",
            "summarise this document",
            "read this pdf",
            "review this document",
            "extract information"
        ]

        if any(keyword in text for keyword in document_keywords):
            return self._result(
                "document_analysis",
                0.95
            )

        # 3. Task planning
        planning_keywords = [
            "create a plan",
            "make a plan",
            "assignment plan",
            "study plan",
            "project plan",
            "break this into tasks",
            "organize my tasks",
            "organise my tasks",
            "what should i do next",
            "plan my work"
        ]

        if any(keyword in text for keyword in planning_keywords):
            return self._result(
                "task_planning",
                0.90
            )

        # 4. Assignment support
        assignment_keywords = [
            "help me with my assignment",
            "write my assignment",
            "improve my assignment",
            "assignment introduction",
            "assignment conclusion",
            "research proposal",
            "research report",
            "academic writing",
            "harvard referencing",
            "assignment section",
            "learning outcome",
            "pass criteria",
            "merit criteria",
            "distinction criteria",
            "assessment criteria",
            "assignment task",
            "unit 16 research methodology"
        ]

        if any(keyword in text for keyword in assignment_keywords):
            return self._result(
                "assignment_support",
                0.90
            )

        # 5. Explicit knowledge questions
        question_patterns = [
            r"^what is\b",
            r"^what are\b",
            r"^explain\b",
            r"^define\b",
            r"^describe\b",
            r"^how does\b",
            r"^how do\b",
            r"^why does\b",
            r"^why is\b",
            r"^can you explain\b"
        ]

        if any(re.search(pattern, text) for pattern in question_patterns):
            return self._result(
                "knowledge_question",
                0.85
            )

        # 6. Default intent
        return self._result(
            "general_question",
            0.50
        )

    def _result(
        self,
        intent: str,
        confidence: float
    ) -> dict[str, Any]:
        return {
            "intent": intent,
            "confidence": confidence,
            "message": "Intent successfully identified."
        }