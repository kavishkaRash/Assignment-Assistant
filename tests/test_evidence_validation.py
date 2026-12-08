from app.knowledge_base.evidence_validator import EvidenceValidator


def test_recommended_requirement():
    validator = EvidenceValidator()

    result = validator.classify_requirement(
        "The recommended word count is 2000 words."
    )

    assert result[0]["classification"] == "recommended"


def test_minimum_requirement():
    validator = EvidenceValidator()

    result = validator.classify_requirement(
        "The minimum word count is 2000 words."
    )

    assert result[0]["classification"] == "minimum"


def test_mandatory_requirement():
    validator = EvidenceValidator()

    result = validator.classify_requirement(
        "Students must submit the assignment."
    )

    assert result[0]["classification"] == "mandatory"


def test_optional_requirement():
    validator = EvidenceValidator()

    result = validator.classify_requirement(
        "This activity is optional."
    )

    assert result[0]["classification"] == "optional"


def test_ambiguous_requirement():
    validator = EvidenceValidator()

    result = validator.classify_requirement(
        "The recommended minimum word count is 2000."
    )

    assert result[0]["classification"] == "ambiguous"


def test_unspecified_requirement():
    validator = EvidenceValidator()

    result = validator.classify_requirement(
        "The assignment contains three sections."
    )

    assert result[0]["classification"] == "unspecified"


def test_empty_evidence():
    validator = EvidenceValidator()

    result = validator.validate([])

    assert result["valid"] is False
    assert result["evidence_count"] == 0


def test_valid_evidence():
    validator = EvidenceValidator()

    results = [
        {
            "content": "The recommended word count is 2000.",
            "source_type": "assignment_brief"
        }
    ]

    result = validator.validate(results)

    assert result["valid"] is True
    assert result["evidence_count"] == 1
    assert "assignment_brief" in result["source_types"]
    
    assert len(result["requirement_classifications"]) == 1

    assert result["requirement_classifications"][0]["classification"] == "recommended"

    assert result["requirement_classifications"][0]["source_type"] == "assignment_brief"