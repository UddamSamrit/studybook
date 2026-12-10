# Studybook

Uddam's study site (Cloudflare Worker `studybook`, https://studybook.samrituddam.com/) and the Telegram bot
"Samrit Uddam Life". Uddam is a Khmer speaker learning English: write plain, simple English.

## Layout

```
apps/web/     the site; published by the Cloudflare Worker (wrangler.jsonc), minus .assetsignore
apps/bot/     todo_bot.py, the Telegram bot (runs from ~/.studybook-bot, not from here)
apps/worker/  index.js, the Worker in front of the files: the login for locked books
tools/        site builders; they write into apps/web
~/.claude/skills/studybook   the studybook skill (/studybook), outside the repo
```

Books are folders under `apps/web/` with a `book.json`, nested by category:
`life/todo`, `english/skills/{reading,listening,speaking,writing}`, `english/ielts/plan`, `it/devops/kubernetes`.
A folder with `unit.json` is a unit, with `page.json` a plain page. `"draft": true` in `book.json` hides a book.
`apps/web/it/interview/` is a private draft: git-ignored, never publish it, never offer to.
`"locked": true` in `book.json` builds the book but keeps it off every public list, the feed and the sitemap;
the Worker asks for a login. `apps/web/it/assurance/` is locked and git-ignored (the repo is public): it lives
only on Uddam's Mac and is deployed from there. `tools/check_locked.mjs` (the Worker's build command) stops a
Cloudflare build of `main` that does not have those files, so it cannot remove the course from the live site. A new locked book also needs its folder in `LOCKED` in
`apps/worker/index.js`, in the `PRIVATE` list in `apps/web/sw.js`, and in `.gitignore`.

## Commands

Run from the repo root with `~/.studybook-venv/bin/python` (Python 3.12). Unit paths are relative to `apps/web`.

```
python tools/render_unit.py <book>/<unit>      unit page from unit.json
python tools/gen_audio.py <book>/<unit>        audio (needs edge-tts: tools/requirements.txt)
python apps/web/<book>/<unit>/draw.py          unit pictures
python tools/build_todo.py life/todo           dashboard page from todo.json
python tools/build_ielts.py english/ielts/plan IELTS page from plan.json
python tools/build_stations.py                 every book page and the homepage
python tools/build_feed.py                     feed.xml
python tools/build_sitemap.py                  sitemap.xml and robots.txt
python tools/build_images.py                   PNG icons, og/ share images, app screenshots (needs Chrome)
python tools/account.py list                   who has an account for the locked books, and what each can open
                                               (add, books, password, remove, push: see the tool's help)
python tools/check_links.py                    must say 0 broken before a PR
node tools/check_offline.mjs <https url>       offline app test: run on the PR's Cloudflare Preview (https);
                                               once: cd tools && npm i --no-save playwright-core
```

After changing content, rebuild what it touches, then run `build_stations.py`, `build_feed.py`,
`build_sitemap.py` and `check_links.py`. Never hand-edit a generated `index.html`: change the JSON or the builder.

## Git and QA (always)

- Branch from `dev` (or from the open PR it depends on), push, open a PR into `dev`. Never commit on,
  or push to, `dev` or `main` directly, and never force-push them without Uddam's OK.
- A QA person tests PRs on `dev`. Put a "How to test" checklist in every PR.
- The live site is the Cloudflare Worker in `wrangler.jsonc` (serves `apps/web`). Deploy with `npx wrangler deploy`
  only from `main` after QA, never from a PR branch. `--dry-run` is fine any time.
- `apps/web/.assetsignore` keeps drafts off the site: keep `it/interview/` in it.
- `apps/web/_headers` sets the security and cache headers. A new outside script, font or image host must be
  added to its Content-Security-Policy, or the browser blocks it.
- Moving or renaming a page changes its public address: say so in the PR.

## The bot

- Standard library only (`apps/bot/requirements.txt` stays empty). Plain text, no emoji in messages.
- Reads `life/todo/todo.json` and `english/ielts/plan/plan.json` from the live site, with a saved copy for offline.
- Secrets live only in the root `.env` (git-ignored) and `~/.studybook-bot/config.env`, template `.env.example`.
  Never commit the token. A new setting goes in both the bot and `.env.example`.
- Deploy only after QA, once the change is on `main`: steps in `apps/bot/README.md`.
- It must post every day (05:00 dashboard, 06:30 IELTS, 21:30 review), so test changes with a copy of
  `~/.studybook-bot` (set `HOME` to a temp folder), never against the live group.
