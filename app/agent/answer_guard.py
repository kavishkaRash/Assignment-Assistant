import re


class AnswerGuard:
    """
    Applies deterministic safeguards to answers
    about recommended assignment word counts.
    """

    def check(self, question, evidence):

        question_lower = question.lower()

        asks_mandatory = bool(
            re.search(
                r"\b(mandatory|compulsory|required)\b",
                question_lower
            )
        )

        asks_recommended_word_count = (
            "recommended" in question_lower
            and bool(
                re.search(
                    r"\b(word count|word limit|words?)\b",
                    question_lower
                )
            )
        )

        if not (
            asks_mandatory
            and asks_recommended_word_count
        ):
            return None

        for item in evidence:

            if item.get("source_type") != "assignment_brief":
                continue

            content = item.get("content", "")

            match = re.search(
                r"The recommended word limit is\s+(\d[\d,]*)\s+words",
                content,
                re.IGNORECASE
            )

            if match:

                word_count = match.group(1)

                return (
                    "The assignment brief labels the research "
                    f"proposal word limit as recommended: "
                    f"{word_count} words.\n\n"
                    "The retrieved assignment brief passage does "
                    "not explicitly clarify whether this recommendation "
                    "is compulsory or specify consequences for "
                    "deviating from it. Therefore, I cannot confirm "
                    "whether it is strictly enforced. Please confirm "
                    "this with your lecturer."
                )

        return None