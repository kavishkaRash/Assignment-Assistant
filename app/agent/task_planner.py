from typing import Any


class TaskPlanner:
    """
    Converts detected user intents into structured execution plans.
    """

    def create_plan(
        self,
        message: str,
        intent_data: dict[str, Any]
    ) -> dict[str, Any]:

        intent = intent_data.get("intent", "general_question")
        message = message.strip()

        plans = {
            "assignment_requirements": [
                "Identify the relevant assignment unit.",
                "Search the assignment brief.",
                "Retrieve relevant requirements and assessment criteria.",
                "Organize the retrieved information.",
                "Present the answer with supporting sources."
            ],

            "knowledge_question": [
                "Understand the user's question.",
                "Search the knowledge base for relevant information.",
                "Retrieve supporting academic material.",
                "Prepare a clear and accurate explanation.",
                "Present the answer with supporting sources."
            ],

            "document_analysis": [
                "Identify the document or file to analyse.",
                "Check whether the document is accessible.",
                "Extract relevant document content.",
                "Analyse the extracted information.",
                "Present the findings."
            ],

            "task_planning": [
                "Understand the user's objective.",
                "Identify the required tasks.",
                "Arrange tasks in a logical sequence.",
                "Identify dependencies and priorities.",
                "Present an actionable plan."
            ],

            "assignment_support": [
                "Understand the assignment-related request.",
                "Identify the relevant unit and assignment requirements.",
                "Retrieve relevant academic evidence.",
                "Prepare the requested academic support.",
                "Check alignment with the assignment requirements."
            ],

            "general_question": [
                "Understand the user's message.",
                "Determine whether knowledge base information is needed.",
                "Prepare an appropriate response.",
                "Check the response for accuracy and relevance.",
                "Present the response clearly."
            ]
        }

        steps = plans.get(
            intent,
            plans["general_question"]
        )

        return {
            "original_message": message,
            "intent": intent,
            "confidence": intent_data.get("confidence", 0.0),
            "total_steps": len(steps),
            "steps": [
                {
                    "step": index + 1,
                    "description": description,
                    "status": "pending"
                }
                for index, description in enumerate(steps)
            ],
            "status": "planned"
        }