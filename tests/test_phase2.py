import pytest

from app.knowledge_base.retriever import KnowledgeBaseRetriever
from app.knowledge_base.context_builder import ContextBuilder


@pytest.fixture
def retriever():
    return KnowledgeBaseRetriever()


@pytest.fixture
def context_builder():
    return ContextBuilder()


def test_unit16_retrieval(retriever):
    results = retriever.search(
        "cybersecurity research privacy",
        limit=5,
        unit="Unit-16"
    )

    assert len(results) > 0
    assert all(item["unit"] == "Unit-16" for item in results)


def test_unit17_retrieval(retriever):
    results = retriever.search(
        "business process information systems",
        limit=5,
        unit="Unit-17"
    )

    assert len(results) > 0
    assert all(item["unit"] == "Unit-17" for item in results)


def test_unit35_retrieval(retriever):
    results = retriever.search(
        "system requirements software design",
        limit=5,
        unit="Unit-35"
    )

    assert len(results) > 0
    assert all(item["unit"] == "Unit-35" for item in results)


def test_unit36_retrieval(retriever):
    results = retriever.search(
        "user experience interface design",
        limit=5,
        unit="Unit-36"
    )

    assert len(results) > 0
    assert all(item["unit"] == "Unit-36" for item in results)


def test_assignment_brief_priority(
    retriever,
    context_builder
):
    results = retriever.search(
        "submission format deliverables proposal final report presentation",
        limit=10,
        unit="Unit-16"
    )

    assert len(results) > 0

    context = context_builder.build_context(results)

    assert "assignment_brief" in context
    assert "Submission format" in context


def test_context_generation(
    retriever,
    context_builder
):
    results = retriever.search(
        "ethical approval human participants informed consent",
        limit=10,
        unit="Unit-16"
    )

    context = context_builder.build_context(results)

    assert isinstance(context, str)
    assert len(context) > 0


def test_empty_search(retriever):
    results = retriever.search(
        "the is and or",
        limit=5
    )

    assert results == []


def test_context_empty_results(context_builder):
    context = context_builder.build_context([])

    assert "No relevant documents" in context


def test_retrieval_limit(retriever):
    results = retriever.search(
        "cybersecurity research privacy",
        limit=3,
        unit="Unit-16"
    )

    assert len(results) <= 3


def test_retrieval_source_metadata(retriever):
    results = retriever.search(
        "research methodology literature review",
        limit=5,
        unit="Unit-16"
    )

    assert len(results) > 0

    required_fields = {
        "section_id",
        "content",
        "source_type",
        "original_file_name",
        "unit",
        "location"
    }

    for result in results:
        assert required_fields.issubset(result.keys())
