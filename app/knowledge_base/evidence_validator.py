import re


class EvidenceValidator:
    """
    Performs deterministic checks on retrieved evidence
    and identifies requirement wording.

    This does not guarantee semantic correctness of AI answers.
    """

    REQUIREMENT_PATTERNS = {
        "recommended": [
            r"\brecommended\b",
            r"\bsuggested\b",
            r"\badvisable\b"
        ],
        "minimum": [
            r"\bminimum\b",
            r"\bat least\b",
            r"\bno less than\b"
        ],
        "maximum": [
            r"\bmaximum\b",
            r"\bno more than\b",
            r"\bup to\b"
        ],
        "mandatory": [
            r"\bmust\b",
            r"\bmandatory\b",
            r"\bcompulsory\b",
            r"\brequired\b",
            r"\bshall\b"
        ],
        "optional": [
            r"\boptional\b",
            r"\bvoluntary\b",
            r"\bmay choose\b"
        ]
    }

    def classify_requirement(self, text):
        """
        Classify requirement wording sentence by sentence.
        Different requirement types in separate sentences
        will not automatically be treated as ambiguous.
        """

        text = (text or "").strip()

        if not text:
            return []

        sentences = re.split(r'(?<=[.!?])\s+', text)

        classifications = []

        for sentence in sentences:
            sentence = sentence.strip()

            if not sentence:
                continue

            matched_types = []

            for requirement_type, patterns in self.REQUIREMENT_PATTERNS.items():
                if any(
                    re.search(pattern, sentence, re.IGNORECASE)
                    for pattern in patterns
                ):
                    matched_types.append(requirement_type)

            if len(matched_types) > 1:
                classification = "ambiguous"
            elif len(matched_types) == 1:
                classification = matched_types[0]
            else:
                classification = "unspecified"

            classifications.append({
                "sentence": sentence,
                "classification": classification
            })

        return classifications

    def validate(self, results):
        """
        Check retrieved evidence availability, source metadata,
        and identify requirement wording in retrieved evidence.

        This does not guarantee semantic correctness
        of generated AI answers.
        """

        if not results:
            return {
                "valid": False,
                "evidence_count": 0,
                "source_types": [],
                "requirement_classifications": [],
                "message": "No supporting evidence was retrieved."
            }

        usable_results = [
            item for item in results
            if (item.get("content") or "").strip()
        ]

        if not usable_results:
            return {
                "valid": False,
                "evidence_count": 0,
                "source_types": [],
                "requirement_classifications": [],
                "message": "Retrieved results contain no usable content."
            }

        source_types = sorted({
            item.get("source_type", "unknown")
            for item in usable_results
        })

        requirement_classifications = []

        for item in usable_results:

            content = item.get("content", "")

            classifications = self.classify_requirement(content)

            for classification in classifications:

                if classification["classification"] == "unspecified":
                    continue

                requirement_classifications.append({
                    "sentence": classification["sentence"],
                    "classification": classification["classification"],
                    "source_type": item.get("source_type", "unknown")
                })

        return {
            "valid": True,
            "evidence_count": len(usable_results),
            "source_types": source_types,
            "requirement_classifications": requirement_classifications,
            "message": "Supporting evidence was retrieved and requirement wording was classified."
        }