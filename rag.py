# ==========================================================
# LearnMate AI — RAG Retrieval Module
# ----------------------------------------------------------
# Purpose:
#   Provide grounded course content retrieval for the
#   LearnMate AI Teaching Agent.
#
# Approach:
#   Markdown ingestion, heading-based chunking,
#   validated OpenAI embeddings, topic-filtered cosine
#   similarity and calibrated relevance filtering.
#
# Output:
#   Structured retrieval responses containing passages,
#   primary citations and supplementary references.
# ==========================================================

from pathlib import Path
from copy import deepcopy
from threading import Lock

import re
import numpy as np

from openai import OpenAI
from dotenv import load_dotenv


# ==========================================================
# 1. Configuration
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent
KNOWLEDGE_BASE_DIR = BASE_DIR / "knowledge_base"

EMBEDDING_MODEL = "text-embedding-3-small"
EMBEDDING_DIM = 1536

TOP_K = 5
MIN_SCORE = 0.26

TOPICS = {
    "llm_prompting": "LLM Fundamentals and Prompt Engineering",
    "rag": "RAG and Embeddings",
    "agents": "AI Agents and Tool Calling",
    "protocols": "MCP and A2A",
    "guardrails": "Guardrails and Evaluation"
}

TOPIC_ALIASES = {
    key.lower(): value
    for key, value in TOPICS.items()
}

TOPIC_ALIASES.update({
    value.lower(): value
    for value in TOPICS.values()
})


# ==========================================================
# 2. External Supporting References
# ==========================================================

EXTERNAL_REFERENCES = {
    "LLM Fundamentals and Prompt Engineering": [
        {
            "title": "OpenAI Prompt Engineering Guide",
            "url": "https://developers.openai.com/api/docs/guides/prompt-engineering"
        },
        {
            "title": "OpenAI Structured Outputs Guide",
            "url": "https://developers.openai.com/api/docs/guides/structured-outputs"
        }
    ],

    "RAG and Embeddings": [
        {
            "title": "OpenAI Retrieval Guide",
            "url": "https://developers.openai.com/api/docs/guides/retrieval"
        },
        {
            "title": "OpenAI Embeddings Guide",
            "url": "https://developers.openai.com/api/docs/guides/embeddings"
        }
    ],

    "AI Agents and Tool Calling": [
        {
            "title": "OpenAI Agents SDK Documentation",
            "url": "https://openai.github.io/openai-agents-python/"
        },
        {
            "title": "OpenAI Agents SDK Tools",
            "url": "https://openai.github.io/openai-agents-python/tools/"
        }
    ],

    "MCP and A2A": [
        {
            "title": "Model Context Protocol Architecture",
            "url": "https://modelcontextprotocol.io/docs/learn/architecture"
        },
        {
            "title": "Agent-to-Agent Protocol Key Concepts",
            "url": "https://a2a-protocol.org/latest/topics/key-concepts/"
        }
    ],

    "Guardrails and Evaluation": [
        {
            "title": "OpenAI Agents SDK Guardrails",
            "url": "https://openai.github.io/openai-agents-python/guardrails/"
        },
        {
            "title": "OpenAI Evaluation Best Practices",
            "url": "https://developers.openai.com/api/docs/guides/evaluation-best-practices"
        }
    ]
}


# ==========================================================
# 3. Runtime State
# ==========================================================

client = None
chunks = []
vectors = None

_index_lock = Lock()


# ==========================================================
# 4. Document Ingestion
# ==========================================================

def load_documents(directory=KNOWLEDGE_BASE_DIR):
    """Load Markdown course documents with metadata."""

    if not directory.is_dir():
        raise FileNotFoundError(
            "Knowledge base directory not found."
        )

    documents = []

    for file in sorted(directory.glob("*.md")):

        topic_key = file.stem

        if topic_key not in TOPICS:
            continue

        content = file.read_text(
            encoding="utf-8"
        ).strip()

        if not content:
            continue

        documents.append({
            "document_id": topic_key,
            "source": file.name,
            "topic": TOPICS[topic_key],
            "content": content
        })

    if set(
        doc["document_id"] for doc in documents
    ) != set(TOPICS):

        raise ValueError(
            "Knowledge base documents are missing or empty."
        )

    return documents


# ==========================================================
# 5. Heading-Based Chunking
# ==========================================================

def chunk_documents(documents):
    """Split Markdown documents into heading-based passages."""

    generated_chunks = []

    for doc in documents:

        sections = re.split(
            r"(?m)^##\s+",
            doc["content"]
        )

        chunk_number = 0

        for section in sections:

            section = section.strip()

            if not section:
                continue

            lines = section.splitlines()

            heading = lines[0].lstrip("#").strip()
            content = "\n".join(lines[1:]).strip()

            if not content:
                continue

            chunk_number += 1

            generated_chunks.append({
                "source_id": (
                    f"{doc['document_id']}_{chunk_number:02d}"
                ),
                "document_id": doc["document_id"],
                "source": doc["source"],
                "source_title": heading,
                "topic": doc["topic"],
                "content": content,
                "external_references": deepcopy(
                    EXTERNAL_REFERENCES[doc["topic"]]
                )
            })

    if not generated_chunks:
        raise ValueError("No chunks generated.")

    source_ids = [
        chunk["source_id"]
        for chunk in generated_chunks
    ]

    if len(source_ids) != len(set(source_ids)):
        raise ValueError("Duplicate source IDs.")

    if set(
        chunk["topic"] for chunk in generated_chunks
    ) != set(TOPICS.values()):

        raise ValueError("Missing course topics.")

    return generated_chunks


# ==========================================================
# 6. OpenAI Client Initialization
# ==========================================================

def get_client():
    """Initialize the OpenAI client only when required."""

    global client

    if client is None:

        load_dotenv(BASE_DIR / ".env")

        client = OpenAI()

    return client


# ==========================================================
# 7. Embedding Generation and Validation
# ==========================================================

def embed(texts):
    """Generate and validate normalized OpenAI embeddings."""

    if not isinstance(texts, (list, tuple)) or not texts:
        raise ValueError(
            "No valid text collection provided."
        )

    if any(
        not isinstance(text, str) or not text.strip()
        for text in texts
    ):
        raise ValueError(
            "Embedding inputs must be non-empty strings."
        )

    response = get_client().embeddings.create(
        model=EMBEDDING_MODEL,
        input=list(texts)
    )

    if len(response.data) != len(texts):
        raise ValueError(
            "Unexpected embedding response count."
        )

    ordered_items = sorted(
        response.data,
        key=lambda item: item.index
    )

    actual_indices = [
        item.index for item in ordered_items
    ]

    if actual_indices != list(range(len(texts))):
        raise ValueError(
            "Invalid embedding response indices."
        )

    embedding_vectors = np.array(
        [item.embedding for item in ordered_items],
        dtype=np.float32
    )

    if embedding_vectors.shape != (
        len(texts), EMBEDDING_DIM
    ):
        raise ValueError(
            "Unexpected embedding dimensions."
        )

    if not np.isfinite(embedding_vectors).all():
        raise ValueError(
            "Non-finite embedding values detected."
        )

    norms = np.linalg.norm(
        embedding_vectors,
        axis=1,
        keepdims=True
    )

    if not np.isfinite(norms).all():
        raise ValueError(
            "Invalid embedding norms detected."
        )

    if np.any(norms <= 1e-12):
        raise ValueError(
            "Zero or near-zero embedding norm detected."
        )

    return embedding_vectors / norms


# ==========================================================
# 8. Lazy Vector Index Initialization
# ==========================================================

def initialize_index():
    """Build the vector index once and reuse it."""

    global chunks, vectors

    with _index_lock:

        if vectors is not None:
            return

        documents = load_documents()

        new_chunks = chunk_documents(documents)

        embedding_texts = [
            (
                f"{chunk['topic']}\n"
                f"{chunk['source_title']}\n"
                f"{chunk['content']}"
            )
            for chunk in new_chunks
        ]

        new_vectors = embed(embedding_texts)

        if new_vectors.shape != (
            len(new_chunks), EMBEDDING_DIM
        ):
            raise ValueError(
                "Vector index dimensions are invalid."
            )

        if not np.isfinite(new_vectors).all():
            raise ValueError(
                "Invalid vector index values."
            )

        if not np.allclose(
            np.linalg.norm(new_vectors, axis=1),
            1.0,
            atol=1e-5
        ):
            raise ValueError(
                "Vector index is not normalized."
            )

        # Publish the index only after successful validation
        chunks = new_chunks
        vectors = new_vectors


# ==========================================================
# 9. Topic Resolution
# ==========================================================

def resolve_topic(topic):
    """Resolve a topic alias or full course topic name."""

    if not isinstance(topic, str):
        return None

    return TOPIC_ALIASES.get(
        topic.strip().lower()
    )


# ==========================================================
# 10. Semantic Similarity Search
# ==========================================================

def similarity_search(
    query,
    topic,
    top_k=TOP_K,
    min_score=MIN_SCORE
):
    """Retrieve ranked passages for a selected course topic."""

    initialize_index()

    if vectors is None:
        raise RuntimeError(
            "Vector index unavailable."
        )

    indices = [
        i for i, chunk in enumerate(chunks)
        if chunk["topic"] == topic
    ]

    if not indices:
        return []

    topic_wide = not query.strip()

    search_query = (
        topic if topic_wide else query.strip()
    )

    query_vector = embed([search_query])[0]

    scores = vectors[indices] @ query_vector

    ranked = sorted(
        zip(indices, scores),
        key=lambda item: item[1],
        reverse=True
    )

    retrieved_sources = []

    for index, score in ranked:

        if not topic_wide and score < min_score:
            continue

        passage = deepcopy(chunks[index])

        passage["score"] = float(score)

        retrieved_sources.append(passage)

        if len(retrieved_sources) >= top_k:
            break

    return retrieved_sources


# ==========================================================
# 11. Public Retrieval Interface
# ==========================================================

def retrieve_content(
    topic: str,
    query: str = "",
    top_k: int = None,
    min_score: float = None
) -> dict:
    """Retrieve relevant course content with source metadata."""

    if top_k is None:
        top_k = TOP_K

    if min_score is None:
        min_score = MIN_SCORE

    result = {
        "status": "success",
        "topic": topic,
        "query": query,
        "retrieved_count": 0,
        "retrieved_sources": [],
        "message": ""
    }

    resolved_topic = resolve_topic(topic)

    if resolved_topic is None:

        result["status"] = "rejected"
        result["message"] = "Unsupported course topic."

        return result

    result["topic"] = resolved_topic

    if not isinstance(query, str):

        result["status"] = "rejected"
        result["message"] = "Query must be a string."

        return result

    if type(top_k) is not int or top_k <= 0:

        result["status"] = "rejected"
        result["message"] = (
            "top_k must be a positive integer."
        )

        return result

    if (
        type(min_score) not in (int, float)
        or not -1 <= min_score <= 1
    ):

        result["status"] = "rejected"
        result["message"] = (
            "Invalid similarity threshold."
        )

        return result

    try:

        sources = similarity_search(
            query=query,
            topic=resolved_topic,
            top_k=top_k,
            min_score=min_score
        )

        result["retrieved_sources"] = sources
        result["retrieved_count"] = len(sources)

        if not sources:

            result["message"] = (
                "No sufficiently relevant course content found."
            )

    except Exception as exc:

        result["status"] = "error"
        result["message"] = (
            f"Retrieval failed: {type(exc).__name__}"
        )

    return result
