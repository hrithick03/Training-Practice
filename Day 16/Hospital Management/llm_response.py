import ollama

LLM_MODEL = "llama3.2:latest"


def validate_llm_response(response):
    """Validate that the LLM response is a non-empty string."""
    if response is None or not isinstance(response, str) or not response.strip():
        raise ValueError("Empty or invalid response received from the LLM.")
    return response.strip()


def generate_rag_answer(question: str, context: str) -> str:
    """Call Ollama llama3.2:latest with RAG context and validate the response."""
    prompt = f"""Answer the question using ONLY the provided context.

Context:
{context}

Question:
{question}

Answer:"""

    try:
        response = ollama.chat(
            model=LLM_MODEL,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0},
        )
        content = response.get("message", {}).get("content", "")
        return validate_llm_response(content)
    except ValueError:
        return "Unable to generate an answer. Please try again."
