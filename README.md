# MAREF community-bot (L1)

Discord L1 support bot: docs RAG (Ollama bge-m3 + sqlite FTS5 fallback), low-confidence escalation.

## Setup
1. Store token in `~/.config/maref/community-bot.env` (`DISCORD_BOT_TOKEN=...`, chmod 600). Never commit it.
2. Build index:
   ```bash
   python -m community_bot.cli reindex --docs /Volumes/1TB-M2/public/maref/docs --db data/community/rag.sqlite
   ```
3. Run (requires discord.py):
   ```bash
   set -a; source ~/.config/maref/community-bot.env; set +a
   python -m community_bot.cli run
   ```

## Design
- Chunk markdown by heading (~2000 chars / 200 overlap)
- Vector channel: local Ollama `bge-m3` (`http://localhost:11434/api/embed`, 1024 dim); cosine in Python (sqlite-vec optional later)
- Fallback channel: SQLite FTS5 keyword search when Ollama/embeddings unavailable
- Threshold: 0.72 initial; below threshold -> exact escalation sentence
- Logs: `data/community/escalations.jsonl` and `.governance/community_bot.jsonl`
- Scope: only `#help` channel or @mention; no DM replies
