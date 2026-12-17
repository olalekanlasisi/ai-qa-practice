"""Knowledge Base MCP server with semantic retrieval (free, local).

Indexes knowledge/*.yaml into a local ChromaDB vector store using its built-in
all-MiniLM-L6-v2 embedding model (downloaded once, ~80 MB, runs on CPU).

First run (downloads the model and builds the index):
    uv run python mcp_servers/kb_server.py --reindex
"""
import sys
from pathlib import Path

import chromadb
import yaml
from mcp.server import MCPServer

ROOT = Path(__file__).resolve().parent.parent
KB_DIR = ROOT / "knowledge"
SECTIONS = ("rules", "scenarios", "known_issues", "best_practices")

client = chromadb.PersistentClient(path=str(ROOT / "data" / "chroma"))
collection = client.get_or_create_collection("qa_knowledge", metadata={"hnsw:space": "cosine"})

mcp = MCPServer("kb")


def _chunks():
    """One chunk per rule/scenario/issue keeps retrieval precise ("retrieve only relevant context")."""
    for path in sorted(KB_DIR.glob("*.yaml")):
        doc = yaml.safe_load(path.read_text()) or {}
        area = doc.get("area", path.stem)
        for section in SECTIONS:
            for i, item in enumerate(doc.get(section) or []):
                text = item if isinstance(item, str) else yaml.safe_dump(item, sort_keys=False).strip()
                yield (
                    f"{path.stem}:{section}:{i}",
                    f"[{area}] {section}: {text}",
                    {"area": area, "kind": section, "source": path.name},
                )


@mcp.tool()
def reindex_knowledge() -> dict:
    """Rebuild the vector index from knowledge/*.yaml. Call after editing knowledge files."""
    existing = collection.get()["ids"]
    if existing:
        collection.delete(ids=existing)
    chunks = list(_chunks())
    if chunks:
        ids, docs, metas = zip(*chunks)
        collection.upsert(ids=list(ids), documents=list(docs), metadatas=list(metas))
    return {"indexed_chunks": len(chunks)}


@mcp.tool()
def list_areas() -> dict:
    """List functional areas in the knowledge base with chunk counts."""
    counts: dict[str, int] = {}
    for meta in collection.get(include=["metadatas"])["metadatas"]:
        counts[meta["area"]] = counts.get(meta["area"], 0) + 1
    return counts


@mcp.tool()
def search_knowledge(query: str, area: str | None = None, kind: str | None = None, top_k: int = 5) -> list[dict]:
    """Semantic search over domain knowledge.

    area: restrict to one functional area (see list_areas), e.g. "login", "checkout".
    kind: one of rules | scenarios | known_issues | best_practices.
    Returns the top_k most relevant chunks with a similarity score (0-1).
    """
    if collection.count() == 0:
        reindex_knowledge()
    filters = [f for f in ({"area": area} if area else None, {"kind": kind} if kind else None) if f]
    where = filters[0] if len(filters) == 1 else ({"$and": filters} if filters else None)
    res = collection.query(
        query_texts=[query], n_results=min(top_k, collection.count()), where=where
    )
    return [
        {"text": doc, "source": meta["source"], "kind": meta["kind"], "score": round(1 - dist, 3)}
        for doc, meta, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0])
    ]


if __name__ == "__main__":
    if "--reindex" in sys.argv:
        print(reindex_knowledge())
    else:
        mcp.run()
