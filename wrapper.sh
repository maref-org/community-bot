#!/bin/zsh
cd /Volumes/1TB-M2/public/community-bot
export HTTPS_PROXY=http://127.0.0.1:7890
export HTTP_PROXY=http://127.0.0.1:7890
export NO_PROXY=127.0.0.1,localhost
export BOT_ROOT=/Volumes/1TB-M2/public/community-bot
export BOT_DB=/Volumes/1TB-M2/public/community-bot/data/community/rag.sqlite
exec .venv/bin/python -m community_bot.cli run >> logs/bot.out.log 2>&1
