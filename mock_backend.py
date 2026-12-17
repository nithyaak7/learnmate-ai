
def mock_backend(topic, difficulty, mode, question=""):
    """Return sample backend responses for UI testing."""

    difficulty = difficulty.lower()
    mode = mode.lower()

    # Standard backend response structure
    response = {
        "status": "success",
        "mode": mode,
        "topic": topic,
        "difficulty": difficulty,
        "answer": "",
        "questions": [],
        "sources": [],
        "message": ""
    }

    # Simulate a rejected request
    if mode == "qa" and "weather" in question.lower():
        response["status"] = "rejected"
        response["message"] = (
            "The question is outside the supported scope."
        )
        return response

    # Mock responses are currently limited to RAG
    if topic != "RAG and Embeddings":
        response["status"] = "error"
        response["message"] = (
            "Mock responses are currently available for RAG only."
        )
        return response

    # Sample source reference
    response["sources"] = [
        {
            "source_id": "rag_01",
            "source": "rag.md"
        }
    ]

    # Explain mode
    if mode == "explain":
        response["answer"] = (
            "RAG combines information retrieval with "
            "language model generation to produce "
            "grounded responses."
        )

    # Question and answer mode
    elif mode == "qa":
        response["answer"] = (
            "RAG retrieves relevant information and "
            "provides it to the language model as context."
        )

    # Quiz mode
    elif mode == "quiz":
        response["questions"] = [
            {
                "question": "What does RAG stand for?",
                "options": [
                    "Retrieval-Augmented Generation",
                    "Random Answer Generation",
                    "Recursive Agent Graph",
                    "Retrieval Agent Gateway"
                ],
                "correct_answer": 0,
                "explanation": (
                    "RAG combines retrieval with generation."
                )
            },
            {
                "question": "What is the purpose of RAG?",
                "options": [
                    "Train an LLM",
                    "Ground responses in retrieved information",
                    "Remove embeddings",
                    "Replace databases"
                ],
                "correct_answer": 1,
                "explanation": (
                    "RAG uses retrieved information "
                    "to ground responses."
                )
            }
        ]

    return response
