"""Run a small local RAG evaluation and write machine-readable results."""
import os
os.environ["DEBUG"] = "true"
import json, time, statistics
from pathlib import Path
from uuid import uuid4
import sys
PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

from app.core.paths import PROJECT_ROOT, PROCESSED_DIR, EVALUATION_DIR
from app.ingestion.loaders.pdf_loader import PDFLoader
from app.chunking.recursive_chunker import RecursiveChunker
from app.core.dependencies import get_embedder, get_qdrant_store
from app.embeddings.models import EmbeddingRecord
from app.llm.ollama_client import OllamaClient
from app.rag.chain import RAGChain

def judge(client, question, reference, answer, context):
    prompt = ("Act as a strict evaluator. Return only JSON with numeric scores 0-1 for "
      "faithfulness, answer_relevance, factual_correctness, context_precision, context_recall. "
      "Use reference answer to assess correctness/recall and retrieved context for grounding/precision. "
      "Question: " + question + "\nReference: " + reference + "\nAnswer: " + answer + "\nContext: " + context[:5000])
    raw = client.generate(prompt).response
    start, end = raw.find("{"), raw.rfind("}")
    if start < 0: raise ValueError("Evaluator did not return JSON: " + raw[:200])
    scores = json.loads(raw[start:end+1])
    keys = ["faithfulness","answer_relevance","factual_correctness","context_precision","context_recall"]
    return {k: max(0.0,min(1.0,float(scores[k]))) for k in keys}

def main():
    cases=json.loads((PROJECT_ROOT/"data/evaluation/dataset.json").read_text(encoding="utf-8"))
    embed=get_embedder(); store=get_qdrant_store(); store.create_collection(embed.dimension)
    rag=RAGChain(); judge_llm=OllamaClient(); rows=[]
    for case in cases:
        source=PROJECT_ROOT/case["file"]
        doc_id=str(uuid4()); doc=PDFLoader().load(source); doc.document_id=doc_id
        chunks=RecursiveChunker().chunk(doc)
        records=embed.embed_chunks(chunks)
        for c,r in zip(chunks,records): r.document_id=doc_id; r.page_number=c.page_number; r.section=c.section
        store.index_embeddings(records)
        # Evaluations run against fresh uniquely scoped fixture IDs, excluding legacy collection points.
        t0=time.perf_counter(); response=rag.ask(case["question"], top_k=5, document_id=doc_id)
        latency=time.perf_counter()-t0
        context="\n\n".join(x.text for x in response.retrieved_chunks)
        try: scores=judge(judge_llm,case["question"],case["reference"],response.answer,context)
        except Exception as ex: scores={"judge_error":str(ex)}
        # Ground-truth evidence hit rate is a transparent dataset-based context recall proxy.
        evidence_recall=(sum(term.lower() in context.lower() for term in case["must_find"])/len(case["must_find"]) if case["must_find"] else float(not context.strip()))
        rows.append({"id":case["id"],"category":case["category"],"question":case["question"],"answer":response.answer,
          "retrieved_documents":sorted(set(r.source_document for r in response.retrieved_chunks)),"retrieved_context":context,
          "latency_seconds":round(latency,3),"scores":scores,"must_find_context_recall":evidence_recall})
        store.delete_document(doc_id)
    metric_keys=[k for k in ("faithfulness","answer_relevance","factual_correctness","context_precision","context_recall") if all(k in x["scores"] for x in rows)]
    summary={k:round(statistics.mean(x["scores"][k] for x in rows),3) for k in metric_keys}
    summary["must_find_context_recall"]=round(statistics.mean(x["must_find_context_recall"] for x in rows),3)
    summary["latency_mean_seconds"]=round(statistics.mean(x["latency_seconds"] for x in rows),3)
    summary["latency_median_seconds"]=round(statistics.median(x["latency_seconds"] for x in rows),3)
    EVALUATION_DIR.mkdir(parents=True,exist_ok=True)
    out={"model":judge_llm.model,"cases":rows,"aggregate":summary}
    (EVALUATION_DIR/"latest_results.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    md=["# Local RAG Evaluation Results","",f"Judge/generator model: `{judge_llm.model}`","",f"Cases: {len(rows)}","","## Aggregate metrics",""]
    md += [f"- **{k.replace('_',' ').title()}:** {v}" for k,v in summary.items()]
    md += ["","Metrics are local Ollama LLM-judge scores except latency and `must_find_context_recall` (dataset term-hit proxy). Interpret judge scores as estimates; manually review individual records in `latest_results.json`.","","## Per-case results",""]
    md += ["| Case | Type | Latency (s) | Faithfulness | Relevance | Correctness | Context precision | Context recall |","|---|---|---:|---:|---:|---:|---:|---:|"]
    for x in rows:
        s=x["scores"]; md.append(f"| {x['id']} | {x['category']} | {x['latency_seconds']} | {s.get('faithfulness','ERR')} | {s.get('answer_relevance','ERR')} | {s.get('factual_correctness','ERR')} | {s.get('context_precision','ERR')} | {s.get('context_recall','ERR')} |")
    (EVALUATION_DIR/"evaluation_report.md").write_text("\n".join(md)+"\n",encoding="utf-8")
    print(json.dumps(summary,indent=2))

if __name__=="__main__": main()
