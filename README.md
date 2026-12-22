# MAREF community-bot (L1)

Discord L1 support bot for the [MAREF community](https://discord.gg/h5yABPP9W4). It answers from the MAREF docs with source citations, and escalates anything it cannot confidently answer.

## What it does
- Scope: `#help` channel and @mentions only (no DM replies)
- Retrieval: local Ollama `bge-m3` embeddings + SQLite FTS5 keyword fallback
- Faithfulness: answer only from retrieved doc chunks; every answer ends with `Source: <doc>#<section>`
- Low confidence or out-of-scope (bug / roadmap / internal tools): exact escalation sentence
  `已转专家流程，24 小时内回复 / Escalated to the expert pipeline — expect a reply within 24 hours.`
- Audit: every Q&A appended to `.governance/community_bot.jsonl`; escalations to `data/community/escalations.jsonl` (runtime files, gitignored)

## Setup
1. Store token in `~/.config/maref/community-bot.env` (`DISCORD_BOT_TOKEN=...`, chmod 600). Never commit it.
2. Install: `python3 -m venv .venv && .venv/bin/pip install discord.py httpx pytest`
3. Build index from the MAREF docs directory:
   ```bash
   python -m community_bot.cli reindex --docs <path-to-maref>/docs --db data/community/rag.sqlite
   ```
4. Run:
   ```bash
   set -a; source ~/.config/maref/community-bot.env; set +a
   python -m community_bot.cli run
   ```

## Acceptance (10 questions, retrieval path)
```bash
python scripts_eval_acceptance.py data/community/rag.sqlite
```
Current result (2026-12-19): **1–7 L1 with citations 7/7** (need ≥5), **8–10 escalate 3/3**.
Threshold calibration record: `data/community/bot_threshold_calibration.md` (0.72 → 0.58 + escalation-intent guard).

## Tests
```bash
python -m pytest -q
```

## Design
- Chunk markdown by heading (~2000 chars / 200 overlap) → 5038 chunks from 309 docs
- Vector channel: local Ollama `bge-m3` (`http://localhost:11434/api/embed`, 1024 dim); cosine in Python
- Fallback channel: SQLite FTS5 keyword search when Ollama/embeddings unavailable
- Dedup: same question within 10 minutes reuses previous answer
