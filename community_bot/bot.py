import json, os, re, time
from .config import get_token
from datetime import datetime, timezone
from pathlib import Path

ESCALATION = "已转专家流程，24 小时内回复 / Escalated to the expert pipeline — expect a reply within 24 hours."
THRESHOLD = float(os.environ.get("BOT_THRESHOLD", "0.58"))
_ESCALATE_INTENT = re.compile(r"(roadmap|when will|future release|found a bug|bug report|doesn't work|drops to|my internal\s+\w+|internal\s+(crm|tool|system|server)|mcp server xxx|support python 3\.1[4-9])", re.I)

def is_escalation_intent(question: str) -> bool:
    return bool(_ESCALATE_INTENT.search(question or ""))
HELP_CHANNEL_NAME = "help"

def decide(hits, question: str = "", threshold: float = THRESHOLD):
    if is_escalation_intent(question):
        return {"decision": "escalate", "text": ESCALATION, "sources": []}
    if not hits:
        return {"decision": "escalate", "text": ESCALATION, "sources": []}
    top = hits[0]
    if top.get("score", 0.0) < threshold:
        return {"decision": "escalate", "text": ESCALATION, "sources": []}
    src = f"{top['path']}#{top.get('section','')}"
    text = top["content"].strip()
    if len(text) > 1500:
        text = text[:1500] + "…"
    return {"decision": "L1", "text": f"{text}\n\nSource: {src}", "sources": [src]}

def append_jsonl(path: str, row: dict):
    p = Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")

def log_decision(question, hits, result, latency_ms, root="."):
    ts = datetime.now(timezone.utc).isoformat()
    if result["decision"] == "escalate":
        append_jsonl(os.path.join(root, "data/community/escalations.jsonl"),
                     {"ts": ts, "question": question, "top_sim_score": (hits[0]["score"] if hits else 0), "chunks_tried": len(hits)})
    append_jsonl(os.path.join(root, ".governance/community_bot.jsonl"),
                 {"ts": ts, "question": question, "retrieval_scores": [h.get("score") for h in hits], "decision": result["decision"], "latency_ms": latency_ms})

def run_bot():
    import discord
    from .rag import search
    intents = discord.Intents.default()
    intents.message_content = True
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("HTTP_PROXY")
    client = discord.Client(intents=intents, proxy=proxy) if proxy else discord.Client(intents=intents)
    db = os.environ.get("BOT_DB", "data/community/rag.sqlite")
    cache = {}
    @client.event
    async def on_ready():
        print(f"logged in as {client.user}")
    @client.event
    async def on_message(message):
        if message.author.bot: return
        in_help = getattr(message.channel, "name", "") == HELP_CHANNEL_NAME
        mentioned = client.user in message.mentions
        if not (in_help or mentioned): return
        q = message.content.replace(f"<@{client.user.id}>", "").strip()
        if not q: return
        key = q.lower()
        now = time.time()
        if key in cache and now - cache[key][0] < 600:
            result = cache[key][1]
        else:
            t0 = time.time()
            hits = search(db, q)
            result = decide(hits, q)
            log_decision(q, hits, result, int((time.time()-t0)*1000), root=os.environ.get("BOT_ROOT", "."))
            cache[key] = (now, result)
        color = 0xe67e22 if result["decision"] == "escalate" else 0x3498db
        embed = discord.Embed(description=result["text"], color=color)
        if result["sources"]:
            embed.set_footer(text="Source: " + ", ".join(result["sources"]))
        await message.reply(embed=embed)
    client.run(get_token())
