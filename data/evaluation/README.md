# Local RAG Evaluation Results

Judge/generator model: `llama3.2:latest`

Cases: 5

## Aggregate metrics

- **Faithfulness:** 0.28
- **Answer Relevance:** 1.0
- **Factual Correctness:** 0.55
- **Context Precision:** 0.85
- **Context Recall:** 0.84
- **Must Find Context Recall:** 0.733
- **Latency Mean Seconds:** 147.35
- **Latency Median Seconds:** 143.986

Metrics are local Ollama LLM-judge scores except latency and `must_find_context_recall` (dataset term-hit proxy). Interpret judge scores as estimates; manually review individual records in `latest_results.json`.

## Per-case results

| Case | Type | Latency (s) | Faithfulness | Relevance | Correctness | Context precision | Context recall |
|---|---|---:|---:|---:|---:|---:|---:|
| aryan_overview | overview | 156.719 | 0.0 | 1.0 | 1.0 | 0.5 | 0.8 |
| aryan_fact | fact | 143.986 | 0.0 | 1.0 | 0.0 | 1.0 | 1.0 |
| nidhi_overview | overview | 205.39 | 0.9 | 1.0 | 0.95 | 0.85 | 0.8 |
| nidhi_fact | fact | 132.958 | 0.5 | 1.0 | 0.8 | 0.9 | 0.6 |
| nidhi_unanswerable | unanswerable | 97.697 | 0.0 | 1.0 | 0.0 | 1.0 | 1.0 |
