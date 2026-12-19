# Bot L1 threshold calibration (2026-12-19)

- Initial threshold 0.72 → 1-7 L1 correct 1/7 (too many false escalations; bge-m3 cosine range for relevant chunks 0.586–0.774)
- Calibrated threshold **0.58** + explicit escalation-intent guard (roadmap / bug / internal tool / future Python) per spec rule 2
- 10-question retrieval acceptance: **1-7 L1 correct 7/7 (need >=5), 8-10 escalate 3/3 OK**
- Index: 5038 chunks from 309 docs, all embedded (Ollama bge-m3); FTS5 fallback available
