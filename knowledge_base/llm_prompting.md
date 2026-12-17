# LLM Prompting

## Language models

Large language models predict tokens conditioned on preceding context. Transformers use attention to relate tokens. Training learns parameters; inference uses those parameters to generate responses. Models can hallucinate plausible but unsupported claims.

## Tokenization and embeddings

- **Tokenization:** Models process text as subword units called tokens rather than raw characters or whole words. Context windows are measured in tokens and cover both input (prompt + history) and output.
- **Embeddings:** Before generating text, tokens are mapped to dense numeric vectors (embeddings) that capture semantic meaning. Similar concepts sit closer together in vector space, which also powers semantic search, clustering, and classification.

## Prompt engineering

A prompt specifies the task, context, constraints, and desired output. Few-shot prompting supplies examples. Structured output constrains the response to a schema, but schema validity does not guarantee factual accuracy.

## Prompting techniques

- **Zero-shot prompting:** Describing the task directly without examples. Works well for straightforward instructions.
- **Few-shot prompting:** Providing 2–5 representative input/output pairs to steer formatting, tone, and edge-case handling.
- **Chain-of-Thought (CoT):** Instructing the model to break down reasoning step by step before giving a final answer, which improves accuracy on math, logic, and multi-step tasks.
- **System vs. user prompts:** Placing persistent rules, persona, and formatting constraints in the system prompt while keeping dynamic task data in the user prompt.
- **Delimiters:** Using XML tags (`<context>...</context>`) or Markdown code blocks to clearly separate instructions from reference data.

## Inference parameters

- **Temperature:** Controls randomness. Lower values (0.0–0.3) produce more deterministic, focused outputs; higher values (0.7–1.0+) increase variety and creativity.
- **Top-p (nucleus sampling):** Restricts token selection to the smallest set of tokens whose cumulative probability exceeds `p`.
- **Max tokens & stop sequences:** Cap response length and halt generation when a specific string is produced.
