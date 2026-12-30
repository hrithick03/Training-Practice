from unittest.mock import patch
import pytest

from llm_response import generate_rag_answer, validate_llm_response


def test_ollama_valid_rag_response():
    answer = generate_rag_answer(
        question="What keyword defines a Python function?",
        context="Python functions are defined using the def keyword.",
    )
    assert isinstance(answer, str)
    assert len(answer) > 0
    assert answer != "Unable to generate an answer. Please try again."


def test_ollama_empty_response_handled():
    with patch("llm_response.ollama.chat", return_value={"message": {"content": ""}}):
        answer = generate_rag_answer("What is RAG?", "RAG stands for Retrieval Augmented Generation.")
        assert answer == "Unable to generate an answer. Please try again."


def test_ollama_whitespace_response_handled():
    with patch("llm_response.ollama.chat", return_value={"message": {"content": "   \n\t  "}}):
        answer = generate_rag_answer("What is RAG?", "RAG stands for Retrieval Augmented Generation.")
        assert answer == "Unable to generate an answer. Please try again."


def test_ollama_none_response_handled():
    with patch("llm_response.ollama.chat", return_value={"message": {"content": None}}):
        answer = generate_rag_answer("What is RAG?", "RAG stands for Retrieval Augmented Generation.")
        assert answer == "Unable to generate an answer. Please try again."


def test_validate_llm_response_raises_on_empty():
    with pytest.raises(ValueError, match="Empty or invalid response"):
        validate_llm_response("")
