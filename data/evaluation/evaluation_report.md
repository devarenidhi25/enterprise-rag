# Local RAG Evaluation Results

Judge/generator model: `llama3.2:latest`

Cases: 5

## Aggregate metrics

- **Faithfulness:** 0.18
- **Answer Relevance:** 1.0
- **Factual Correctness:** 0.76
- **Context Precision:** 0.814
- **Context Recall:** 0.67
- **Must Find Context Recall:** 0.733
- **Latency Mean Seconds:** 123.188
- **Latency Median Seconds:** 124.678

Metrics are local Ollama LLM-judge scores except latency and `must_find_context_recall` (dataset term-hit proxy). Interpret judge scores as estimates; manually review individual records in `latest_results.json`.

## Per-case results

| Case | Type | Latency (s) | Faithfulness | Relevance | Correctness | Context precision | Context recall |
|---|---|---:|---:|---:|---:|---:|---:|
| aryan_overview | overview | 137.368 | 0.9 | 1.0 | 1.0 | 0.8 | 0.95 |
| aryan_fact | fact | 124.678 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| nidhi_overview | overview | 103.401 | 0.0 | 1.0 | 0.8 | 0.6 | 0.4 |
| nidhi_fact | fact | 112.207 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| nidhi_unanswerable | unanswerable | 138.287 | 0.0 | 1.0 | 0.0 | 0.67 | 0.0 |
