import pytest

from tools.destination_rag import search_destination_guide


def test_rag_returns_relevant_results():
    results = search_destination_guide("What should I pack for Tokyo?")

    assert isinstance(results, list)
    assert len(results) > 0
    assert any("Tokyo" in result for result in results)


def test_rag_rejects_empty_query():
    with pytest.raises(ValueError, match="Query must be a non-empty string"):
        search_destination_guide("")


def test_rag_rejects_whitespace_query():
    with pytest.raises(ValueError, match="Query must be a non-empty string"):
        search_destination_guide("   ")