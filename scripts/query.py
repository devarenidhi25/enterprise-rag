"""
Simple CLI to ask a question through the RAG pipeline.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.rag.chain import RAGChain


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python scripts/query.py \"your question\"")
        return

    question = " ".join(sys.argv[1:])
    chain = RAGChain()
    response = chain.ask(question)
    print(response.answer)


if __name__ == "__main__":
    main()
