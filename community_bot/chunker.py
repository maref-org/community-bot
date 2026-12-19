import re
from pathlib import Path

def chunk_markdown(path: str, text: str, max_chars: int = 2000, overlap: int = 200):
    parts = re.split(r'(?m)^(#{1,6}\s+.*)$', text)
    chunks = []
    section = "intro"
    buf = ""
    def flush():
        nonlocal buf
        buf = buf.strip()
        if not buf:
            return
        if len(buf) <= max_chars:
            chunks.append({"path": path, "section": section, "content": buf})
        else:
            start = 0
            while start < len(buf):
                end = min(len(buf), start + max_chars)
                chunks.append({"path": path, "section": section, "content": buf[start:end]})
                if end >= len(buf):
                    break
                start = end - overlap
        buf = ""
    for i, p in enumerate(parts):
        if i % 2 == 1:
            flush()
            section = p.strip().lstrip('#').strip() or "section"
        else:
            buf += p
    flush()
    return chunks

def load_docs(docs_dir: str):
    root = Path(docs_dir)
    out = []
    for p in sorted(root.rglob("*.md")):
        if any(part in ("node_modules", "build", "dist") for part in p.parts):
            continue
        try:
            txt = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        rel = str(p.relative_to(root))
        out.extend(chunk_markdown(rel, txt))
    return out
