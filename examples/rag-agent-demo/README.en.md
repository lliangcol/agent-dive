# RAG Agent Demo

This dependency-free minimal RAG example demonstrates an embedded teaching corpus, bag-of-words vectors, cosine-similarity retrieval, source preservation, and answer formatting.

## Run immediately

```bash
python examples/rag-agent-demo/rag.py "What is an AI agent?"
```

It runs on Python 3.10+. The example does not call a real embedding model or LLM. `generate()` returns the highest-scoring text and displays the retrieved context, so its output is an observable teaching result rather than proof of generation quality.

## Boundaries

- `DEFAULT_CHUNKS` contains public teaching text; it does not ingest local or private documents.
- `tokenize()` handles only English letters and digits and is not a Chinese-language retriever.
- `retrieve()` requires `top_k >= 0` and returns results in descending cosine-score order.
- Production use should replace the embedding, chunking, and generation logic and separately evaluate recall, citation correctness, and prompt-injection risk.
