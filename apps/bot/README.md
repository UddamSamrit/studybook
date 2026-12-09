# Telegram bot: Samrit Uddam Life

`todo_bot.py` posts the daily dashboard to the Telegram group, the IELTS study plan, and the end-of-day
review reminder, and keeps the history. Standard library only (Python 3.12): `requirements.txt` lists no packages, so there is nothing to install.

| Time (default) | Message | Setting in config.env |
|---|---|---|
| 05:00 | Daily dashboard (2 messages) | `MORNING_HOUR` |
| 06:30 | Today's IELTS plan | `IELTS_TIME` |
| 21:30 | End-of-day review | `EVENING_TIME` |

It reads its lists from the live site, so the page and the bot always match:

- `apps/web/life/todo/todo.json` (the dashboard)
- `apps/web/english/ielts/plan/plan.json` (the IELTS plan)

## Where it runs

On the Mac, from `~/.studybook-bot/` (never from this repo):

```
~/.studybook-bot/config.env     TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, ... (secret, never commit)
~/.studybook-bot/history.db     ticks, notes, time tracking
~/.studybook-bot/todo_bot.py    a copy of apps/bot/todo_bot.py
```

First time: `cp .env.example .env` at the repo root, put in the token and the group id, then
`cp .env ~/.studybook-bot/config.env`. `.env` is git-ignored because the repo is public.
The bot reads the first that exists: `$STUDYBOOK_ENV`, the root `.env` (run from the repo),
`~/.studybook-bot/config.env`.

The LaunchAgent `com.studybook.todobot` keeps it running.

## Deploy a new version (after QA, once it is on main)

```
cp ~/.studybook-bot/todo_bot.py ~/.studybook-bot/todo_bot.py.backup-$(date +%F)
cp apps/bot/todo_bot.py ~/.studybook-bot/todo_bot.py
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.studybook.todobot.plist 2>/dev/null  # if it is not loaded
launchctl kickstart -k gui/$(id -u)/com.studybook.todobot
tail -f ~/.studybook-bot/bot.log
```

Test one message without the loop: `~/.studybook-venv/bin/python ~/.studybook-bot/todo_bot.py --once`.
