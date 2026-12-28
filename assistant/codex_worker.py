"""Answer codex searches for the codex tool server. Executed by LDR's own Python, not the project's.

The index needs LangChain, which only LDR's venv has, so like ldr_runner.py this file runs
there and imports nothing from the assistant package: only the standard library and
codex_index.py beside it. It reads one {"query": "..."} per line on stdin and writes one
line per query on stdout: {"hits": [{"title", "page", "text"}]} or {"error": "..."}. It
ends when stdin closes.

    codex_worker.py <index_dir> <embed_url> <served_model> <index_model> <k>
"""
import json
import os
import sys


def load(index_dir: str, url: str, served: str, built_with: str, k: int):
    """The codex retriever, embedding with the model `served`. codex_index picks the query
    prefix from the model's name, so it must pick by `built_with`, the model the index was
    built with: the same weights can be served under another name."""
    import codex_index   # beside this file, which Python puts on sys.path
    make = codex_index.embeddings

    def embeddings(url, model):
        embedder = make(url, built_with)
        embedder.model = served
        return embedder

    codex_index.embeddings = embeddings
    try:
        return codex_index.load_retriever(index_dir, url, served, k)
    finally:
        codex_index.embeddings = make


def serve(load_retriever, lines, out) -> None:
    """The loop. The index is loaded on the first query, and again after a failed load."""
    retriever = None
    for line in lines:
        try:
            query = json.loads(line)["query"]
            retriever = retriever or load_retriever()
            reply = {"hits": [{"title": d.metadata.get("title", ""), "page": d.metadata.get("page"),
                               "text": d.page_content} for d in retriever.invoke(query)]}
        except Exception as exc:   # one failed search must not end the worker
            reply = {"error": f"{type(exc).__name__}: {str(exc)[:300]}"}
        out.write(json.dumps(reply, default=str) + "\n")
        out.flush()


def main() -> None:
    index_dir, url, served, built_with, k = sys.argv[1:]
    out = os.fdopen(os.dup(1), "w", encoding="utf-8")   # keep the real stdout for the replies
    os.dup2(2, 1)                 # and send stray prints, also from C libraries, to stderr
    sys.stdout = sys.stderr
    sys.stdin.reconfigure(encoding="utf-8")
    serve(lambda: load(index_dir, url, served, built_with, int(k)), sys.stdin, out)


if __name__ == "__main__":
    main()
