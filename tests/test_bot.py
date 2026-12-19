from community_bot.chunker import chunk_markdown
from community_bot.bot import decide, ESCALATION
from community_bot.rag import build_index, search

def test_chunker_headings():
    cs = chunk_markdown("a.md", "# Intro\nalpha\n## Install\nbeta")
    assert [c["section"] for c in cs] == ["Intro", "Install"]

def test_decide_escalates_low_or_empty():
    assert decide([])["decision"] == "escalate"
    assert decide([{"score": 0.5, "path": "a.md", "section": "x", "content": "c"}])["text"] == ESCALATION
    r = decide([{"score": 0.9, "path": "docs/a.md", "section": "Install", "content": "pip install maref"}])
    assert r["decision"] == "L1" and "Source: docs/a.md#Install" in r["text"]

def test_fts_fallback(tmp_path):
    docs = tmp_path / "docs"; docs.mkdir()
    (docs / "a.md").write_text("# Install\npip install maref\n## Port\nuse --port 8000", encoding="utf-8")
    db = tmp_path / "rag.sqlite"
    build_index(str(docs), str(db), embed_fn=None)
    hits = search(str(db), "port", embed_fn=None)
    assert hits and hits[0]["channel"] == "fts" and "port" in hits[0]["content"].lower()
