import json, math, os, sqlite3, urllib.request
from pathlib import Path
from .chunker import load_docs

OLLAMA = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
MODEL = os.environ.get("EMBED_MODEL", "bge-m3")

def embed_batch(texts):
    req = urllib.request.Request(
        f"{OLLAMA}/api/embed",
        data=json.dumps({"model": MODEL, "input": texts}).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.loads(r.read().decode())
    return d["embeddings"]

def build_index(docs_dir: str, db_path: str, embed_fn=embed_batch):
    chunks = load_docs(docs_dir)
    db = Path(db_path); db.parent.mkdir(parents=True, exist_ok=True)
    if db.exists(): db.unlink()
    conn = sqlite3.connect(db)
    conn.execute("CREATE TABLE chunks(id INTEGER PRIMARY KEY, path TEXT, section TEXT, content TEXT, embedding TEXT)")
    conn.execute("CREATE VIRTUAL TABLE chunks_fts USING fts5(path, section, content)")
    vectors = []
    embs = [None] * len(chunks)
    if embed_fn and chunks:
        B = 32
        for s in range(0, len(chunks), B):
            batch = chunks[s:s+B]
            try:
                vs = embed_fn([c["content"] for c in batch])
                for j, v in enumerate(vs):
                    embs[s+j] = v
            except Exception:
                pass
    for i, c in enumerate(chunks):
        vec = embs[i]
        conn.execute("INSERT INTO chunks(id,path,section,content,embedding) VALUES(?,?,?,?,?)",
                     (i, c["path"], c["section"], c["content"], json.dumps(vec) if vec else None))
        conn.execute("INSERT INTO chunks_fts(rowid,path,section,content) VALUES(?,?,?,?)",
                     (i, c["path"], c["section"], c["content"]))
        if vec: vectors.append((i, c, vec))
    conn.commit(); conn.close()
    return {"chunks": len(chunks), "embedded": len(vectors)}

def _cos(a, b):
    dot = sum(x*y for x, y in zip(a, b))
    na = math.sqrt(sum(x*x for x in a)); nb = math.sqrt(sum(y*y for y in b))
    return dot/(na*nb) if na and nb else 0.0

def search(db_path: str, query: str, embed_fn=embed_batch, top_k: int = 3):
    conn = sqlite3.connect(db_path)
    # vector channel (best effort)
    try:
        qv = embed_fn([query])[0]
        rows = conn.execute("SELECT path,section,content,embedding FROM chunks WHERE embedding IS NOT NULL").fetchall()
        scored = []
        for path, section, content, emb in rows:
            v = json.loads(emb)
            scored.append({"path": path, "section": section, "content": content, "score": _cos(qv, v), "channel": "vector"})
        if scored:
            scored.sort(key=lambda x: x["score"], reverse=True)
            conn.close()
            return scored[:top_k]
    except Exception:
        pass
    # FTS5 fallback
    terms = " OR ".join(t for t in query.replace('"', ' ').split() if t)
    try:
        rows = conn.execute(
            "SELECT c.path,c.section,c.content,bm25(chunks_fts) FROM chunks_fts JOIN chunks c ON c.id=chunks_fts.rowid "
            "WHERE chunks_fts MATCH ? ORDER BY bm25(chunks_fts) LIMIT ?", (terms, top_k)).fetchall()
        out = [{"path": r[0], "section": r[1], "content": r[2], "score": 1.0/(1.0+abs(r[3])), "channel": "fts"} for r in rows]
    except Exception:
        out = []
    conn.close()
    return out
