# RAG

## Retrieval augmented generation

RAG retrieves relevant external passages before generating an answer. It grounds responses in supplied evidence and can update knowledge without retraining the language model. Retrieval quality limits answer quality.

## Embeddings and similarity

Embeddings represent text as numeric vectors. Semantic search compares query and document vectors using cosine similarity, the normalized dot product. Top-k retrieval selects the highest scoring passages. A relevance threshold can reject weak matches.

## Chunking and citations

Chunking divides documents into coherent passages. Small chunks may lose context; large chunks may dilute relevance. Overlap can preserve boundary context. Stable source identifiers allow citations to be checked against retrieved passages.

Common chunking strategies include:
- **Fixed-size with overlap:** Splits text by character or token count; simple but can cut mid-sentence.
- **Recursive / structure-aware:** Splits along natural boundaries (headings, paragraphs, sentences) to keep semantic units intact.
- **Semantic chunking:** Groups sentences based on embedding similarity shifts between adjacent segments.

## Retrieval strategies

- **Dense retrieval:** Uses vector embeddings to match meaning even when exact keywords differ.
- **Sparse (lexical) retrieval:** Uses keyword algorithms like BM25; excels at exact matches such as product codes, names, and acronyms.
- **Hybrid search:** Combines dense and sparse scores (often via Reciprocal Rank Fusion) to get the strengths of both.
- **Metadata filtering:** Narrows the search space by date, document type, tenant ID, or access permissions before or during similarity search.

## Query transformation and reranking

- **Query rewriting:** Rephrases conversational follow-ups into standalone search queries.
- **Multi-query / HyDE:** Generates multiple query variations or a hypothetical answer document to improve recall on ambiguous questions.
- **Reranking:** Passes the initial top-k candidates through a cross-encoder model that scores query-passage pairs jointly, improving precision before sending the final context to the LLM.

## Evaluation

- **Retrieval metrics:** Measure whether the right passages were found using Recall@k, Mean Reciprocal Rank (MRR), and NDCG.
- **Generation metrics:** Measure **faithfulness** (are all claims supported by the retrieved context?) and **answer relevance** (does the response actually address the user's question?).
