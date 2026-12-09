# Uddam's Studybook

## About me

**Samrit Uddam** · software developer from Cambodia

- Software developer at Wintex Mega Plus, and CTO of SOCHEATAAI
- Khmer is my first language; I am learning English every day, aiming for **IELTS Band 9.0**
- Learning DevOps and Kubernetes, and building startup ideas on the side
- Website: [samrituddam.com](https://samrituddam.com/) · GitHub: [@UddamSamrit](https://github.com/UddamSamrit)

I built this studybook to learn in public: English, IT, and a daily system for my life.

## The site

A free study site with Khmer translations. It's a shelf of books, and each book has its own units. Open it on your phone and add it to your home screen, and it works like an app.

**Open the site: https://uddamsamrit.github.io/studybook/**

The books (inside apps/web/):

```
apps/web/
├── life/
│   └── todo/                 Samrit Uddam Life: the daily dashboard
├── english/
│   ├── skills/               The 4 skills
│   │   ├── reading/
│   │   ├── listening/
│   │   ├── speaking/         Introducing yourself
│   │   └── writing/
│   └── ielts/
│       └── plan/             IELTS: the 6-month plan
└── it/
    └── devops/
        └── kubernetes/       Kubernetes: zero to hero (steps 0–11)
```

A category is just a folder with a `book.json`. To add one (for example `it/cloud/aws/`), make the
folders under `apps/web/`, put a `book.json` in each, and run `python tools/build_stations.py`.

Each unit is one page with four tabs:

| Tab | What it's for |
|---|---|
| **Cards** | One idea per card: a flat picture, an English line, the Khmer meaning and a native voice. |
| **Q&A** | Common mistakes first, then real questions. Answer in your head, then tap to check. |
| **Vocab** | The unit's words in groups, with audio. Hide either side to test yourself. |
| **Full** | The whole unit as one page you can read or print. |

## How to study

1. Look at the picture and say the English line in your head.
2. Tap to check, then listen to the voice.
3. Turn on **Hide** to see a blank and recall the line first.
4. Use **Focus** to go through the unit one card at a time.

## Books

### English > The 4 skills · [open](https://uddamsamrit.github.io/studybook/english/skills/)

| Skill | What it trains | Units |
|---|---|---|
| [Reading](https://uddamsamrit.github.io/studybook/english/skills/reading/) | Read short texts and understand the key words | coming soon |
| [Listening](https://uddamsamrit.github.io/studybook/english/skills/listening/) | Native audio at a calm speed | coming soon |
| [Speaking](https://uddamsamrit.github.io/studybook/english/skills/speaking/) | Lines for real conversations | [Introducing yourself](https://uddamsamrit.github.io/studybook/english/skills/speaking/introducing-yourself/) |
| [Writing](https://uddamsamrit.github.io/studybook/english/skills/writing/) | Clear sentences for messages, emails and reports | coming soon |

### English > IELTS · [open](https://uddamsamrit.github.io/studybook/english/ielts/)

A 6-month plan from beginner, 2 hours a day, 6 days a week: [the plan](https://uddamsamrit.github.io/studybook/english/ielts/plan/).
The Telegram bot sends today's IELTS plan every morning at 6:30 (write `/ielts` to see it any time).
The plan lives in `apps/web/english/ielts/plan/plan.json`; rebuild the page with `python tools/build_ielts.py english/ielts/plan`.

### IT > DevOps > Kubernetes: zero to hero · [open](https://uddamsamrit.github.io/studybook/it/devops/kubernetes/)

| Step | Unit | Link |
|---|---|---|
| 0 | Kubernetes basics | [open](https://uddamsamrit.github.io/studybook/it/devops/kubernetes/00-basics/) |
| 1 | Containers and images | [open](https://uddamsamrit.github.io/studybook/it/devops/kubernetes/01-containers/) |
| 2 | Pods and kubectl | [open](https://uddamsamrit.github.io/studybook/it/devops/kubernetes/02-pods/) |
| 3 | Deployments and rollouts | [open](https://uddamsamrit.github.io/studybook/it/devops/kubernetes/03-deployments/) |
| 4 | Services and Ingress | [open](https://uddamsamrit.github.io/studybook/it/devops/kubernetes/04-services/) |
| 5 | ConfigMaps and Secrets | [open](https://uddamsamrit.github.io/studybook/it/devops/kubernetes/05-config/) |
| 6 | Volumes and StatefulSets | [open](https://uddamsamrit.github.io/studybook/it/devops/kubernetes/06-storage/) |
| 7 | Scaling and health checks | [open](https://uddamsamrit.github.io/studybook/it/devops/kubernetes/07-scaling/) |
| 8 | Helm and namespaces | [open](https://uddamsamrit.github.io/studybook/it/devops/kubernetes/08-helm/) |
| 9 | Monitoring and debugging | [open](https://uddamsamrit.github.io/studybook/it/devops/kubernetes/09-monitoring/) |
| 10 | Security and RBAC | [open](https://uddamsamrit.github.io/studybook/it/devops/kubernetes/10-security/) |
| 11 | CI/CD and GitOps | [open](https://uddamsamrit.github.io/studybook/it/devops/kubernetes/11-production/) |

Old links (before the move to categories) no longer work: use the links above.

An AI can read every unit as text from the feed: [feed.xml](https://uddamsamrit.github.io/studybook/feed.xml).

## Samrit Uddam Life

The system for my life: one daily dashboard on the site ([open](https://uddamsamrit.github.io/studybook/life/todo/)) and in a Telegram bot.
It covers the top 3 priorities, Wintex work, learning, SOCHEATAAI, leadership, a startup idea a day, new people and community,
a timed plan from 5:00 to 22:00 with time tracking, and an end-of-day review. The bot posts it at 5:00, reminds me at 21:30, and keeps
the history for /today, /week, /month and /year. The list lives in `apps/web/life/todo/todo.json`; the bot is `apps/bot/todo_bot.py` (see `apps/bot/README.md`).

## More English practice

| Site | Use it for |
|---|---|
| [YouGlish](https://youglish.com/) | Type a word or phrase (for example "idempotent" or "trade-off") and hear real people say it in YouTube videos. |
| [VOA Learning English](https://learningenglish.voanews.com/) | Slow, clear news in American English, with the full text under each story. |
| [BBC Learning English](https://www.bbc.co.uk/learningenglish) | Short courses, grammar, pronunciation and "6 Minute English" in British English. |

## Add a unit or a book

Units are built with the [studybook skill](https://github.com/1l3oth/studybook). In Claude Code, open this folder and type:

```
/studybook make a unit about <topic> in english/skills/listening
```

A **book** is a folder with a `book.json` (title, Khmer title, description, order). A folder with a `book.json` inside a book is a section. A folder with a `unit.json` is a unit. Add `"draft": true` to a `book.json` to keep that book off the site while you work on it.

What happens behind the scenes:

```
apps/web/<book>/<unit>/unit.json           # the content: cards, Q&A, words (write this first)
python apps/web/<book>/<unit>/draw.py      # flat SVG pictures      -> img/
python tools/gen_audio.py <book>/<unit>    # native voice (edge-tts) -> audio/
python tools/render_unit.py <book>/<unit>  # the unit page          -> index.html
python tools/build_stations.py             # every book page and the homepage
python tools/build_feed.py                 # feed.xml
git push, PR into dev, QA, merge to main   # the Pages Action publishes apps/web
```

Run these from the top of the repo. `<book>/<unit>` paths are inside `apps/web/`. You need Python 3.12+ and `python -m pip install -r tools/requirements.txt` (only `edge-tts`, for audio; `build_images.py` also needs Chrome). The bot needs no packages: `apps/bot/requirements.txt` is empty on purpose, so it starts on any Mac with plain Python.

## Folder layout

```
studybook/
├── .claude/skills/studybook/   the studybook skill (local only, not in git)
├── .github/workflows/pages.yml publishes apps/web to GitHub Pages on every push to main
├── apps/
│   ├── web/                    the study site (everything here is served)
│   │   ├── index.html          homepage: one "station" per book
│   │   ├── <book>/book.json    a book or category: title, Khmer title, description, order
│   │   ├── <book>/<unit>/      one unit: unit.json, draw.py, index.html, img/, audio/
│   │   ├── public/assets/      shared styles and the page script
│   │   ├── public/icons/       app and browser icons
│   │   ├── site.json           site title, study language (en) and translation language (Khmer)
│   │   └── manifest.webmanifest, sw.js, offline.html   make the site installable (keep them at the top of apps/web)
│   └── bot/                    the Telegram bot (Samrit Uddam Life + IELTS reminders)
└── tools/                      builders (render, audio, stations, feed, pictures) and hub_template.html
```
