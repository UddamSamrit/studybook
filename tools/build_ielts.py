# -*- coding: utf-8 -*-
"""Build the IELTS plan page from <folder>/plan.json (the same file the Telegram bot reads).

    python tools/build_ielts.py english/ielts/plan

Writes <folder>/index.html and <folder>/page.json (so the IELTS book page lists it). The page
shows which month and study day you are on, counted from "start" in plan.json. Weekly checklist
ticks are saved in this browser and reset each Monday.
"""
import html
import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pagekit  # noqa: E402
import sitecfg  # noqa: E402

CFG = sitecfg.load()
ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'apps', 'web')


def e(s):
    return html.escape(s or '', quote=True)


def main():
    rel = sys.argv[1].strip('/')
    d = os.path.join(ROOT, rel)
    p = json.load(io.open(os.path.join(d, 'plan.json'), encoding='utf-8'))
    up = '../' * (rel.count('/') + 1)
    parent = os.path.join(os.path.dirname(d), 'book.json')
    back = json.load(io.open(parent, encoding='utf-8'))['title'] if os.path.isfile(parent) else 'Back'
    minutes = sum(x['min'] for x in p['daily'])

    months = ''.join(
        f'    <li class="month" data-n="{m["n"]}"><div class="mh"><b>Month {m["n"]}</b> {e(m["title"])}<span class="lvl">{e(m["level"])}</span><span class="band">{e(m.get("band", ""))}</span><span class="now">NOW</span></div>\n'
        f'      <ul>{"".join(f"<li>{e(g)}</li>" for g in m["goals"])}</ul></li>\n' for m in p['months'])
    daily = ''.join(
        f'      <tr><td class="tm">{x["min"]} min</td><td><b>{e(x["skill"])}</b> <span class="km" lang="km">{e(x["km"])}</span></td><td>{e(x["do"])}</td></tr>\n'
        for x in p['daily'])
    weekly = ''.join(
        f'      <li><label><input type="checkbox" data-w="{i}"><span class="box"></span><span>{e(w)}</span></label></li>\n'
        for i, w in enumerate(p['weekly']))
    res = ''.join(f'      <li><a href="{e(r["url"])}" rel="noopener">{e(r["name"])}</a><span>{e(r["use"])}</span></li>\n' for r in p['resources'])
    words = ''.join(f'      <tr><td><b>{e(w["en"])}</b></td><td class="km" lang="km">{e(w["km"])}</td></tr>\n' for w in p['day1']['words'])
    lines = ''.join(f'<li>{e(x)}</li>' for x in p['day1']['lines'])
    teacher = ''.join(f'<li>{e(x)}</li>' for x in p['teacher'])
    road = ''.join(f'      <tr><td class="tm">{e(r["when"])}</td><td><b>{e(r["band"])}</b><br><span class="mute">{e(r["do"])}</span></td></tr>\n' for r in p.get('road', []))

    page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(p["title"])} · Studybook</title>
<meta name="description" content="{e(p["description"])}">
{pagekit.seo_head(CFG, rel, p["title"] + " · " + CFG.get("title", ""), p["description"], {"@type": "Course", "provider": {"@type": "Person", "name": "Samrit Uddam", "url": "https://samrituddam.com/"}, "inLanguage": "en", "educationalLevel": p["level"], "timeRequired": "P6M"})}
<meta name="theme-color" content="#1C2A4A">
<link rel="manifest" href="{up}manifest.webmanifest">
<link rel="icon" href="{up}public/icons/icon.svg" type="image/svg+xml">
<link rel="preload" href="{up}public/fonts/gothic-a1-800-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{up}public/fonts/gothic-a1-400-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}public/assets/fonts.css">
<style>
:root{{--bg:#F4F6FA;--card:#FFFFFF;--ink:#23262D;--mute:#5A6270;--line:#DDE1E8;--navy:#1C2A4A;--c:#D7372B}}
@media (prefers-color-scheme: dark){{:root{{--bg:#12151C;--card:#1B2029;--ink:#E8EAEE;--mute:#9AA3B2;--line:#2C3340;--c:#FF6B5E}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Gothic A1",system-ui,sans-serif}}
.km{{font-family:"Noto Sans Khmer","Gothic A1",sans-serif}}
.wrap{{max-width:760px;margin:0 auto}}
header{{background:var(--navy);color:#fff;padding:18px 16px 16px}}
header a.back{{color:#fff;opacity:.85;text-decoration:none;font-weight:700;font-size:.9rem}}
header h1{{margin:.3rem 0 .1rem;font-size:1.5rem;line-height:1.25}}
header p{{margin:0;opacity:.85}}
.stats{{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:14px}}
.stats div{{background:rgba(255,255,255,.12);border-radius:10px;padding:8px;text-align:center}}
.stats b{{display:block;font-size:1.25rem}}
.stats span{{font-size:.75rem;opacity:.85}}
.today{{margin-top:12px;font-weight:700}}
main{{padding:16px}}
section{{background:var(--card);border:1px solid var(--line);border-left:6px solid var(--c);border-radius:12px;padding:14px;margin:0 0 14px}}
h2{{font-size:1.05rem;margin:0 0 8px}}
.honest{{border-left-color:#F5B700}}
ol,ul{{margin:0;padding:0;list-style:none}}
.month{{border-top:1px solid var(--line);padding:10px 0}}
.month:first-child{{border-top:0}}
.month ul{{padding-left:1.1em;list-style:disc;color:var(--mute);font-size:.93rem}}
.mh{{display:flex;flex-wrap:wrap;gap:4px 8px;align-items:baseline}}
.lvl{{font-size:.75rem;font-weight:800;border:1.5px solid var(--c);color:var(--c);border-radius:999px;padding:0 8px}}
.band{{font-size:.75rem;font-weight:800;color:var(--mute)}}
.mute{{color:var(--mute);font-size:.92rem}}
.now{{display:none;font-size:.7rem;font-weight:800;color:#fff;background:var(--c);border-radius:4px;padding:1px 6px}}
.month.cur .now{{display:inline}}
.month.cur{{background:color-mix(in srgb,var(--c) 7%,transparent);margin:0 -8px;padding:10px 8px;border-radius:8px}}
table{{width:100%;border-collapse:collapse}}
td,th{{padding:8px 6px;border-top:1px solid var(--line);vertical-align:top;text-align:left}}
th{{border-top:0;font-size:.78rem;color:var(--mute);font-weight:700}}
tr:first-child td{{border-top:0}}
.tm{{font-family:ui-monospace,Menlo,monospace;font-weight:700;white-space:nowrap;color:var(--mute)}}
.note{{color:var(--mute);font-size:.92rem;margin:8px 0 0}}
label{{display:flex;gap:12px;cursor:pointer;padding:8px 0;border-top:1px solid var(--line)}}
li:first-child label{{border-top:0}}
input[type=checkbox]{{position:absolute;opacity:0;width:1px;height:1px}}
.box{{flex:none;width:24px;height:24px;border:2px solid var(--c);border-radius:6px;display:grid;place-items:center}}
input:checked+.box{{background:var(--c)}}
input:checked+.box::after{{content:"";width:6px;height:11px;border:solid #fff;border-width:0 3px 3px 0;transform:rotate(45deg) translate(-1px,-1px)}}
input:focus-visible+.box{{outline:3px solid #F5B700;outline-offset:2px}}
input:checked~span:last-child{{text-decoration:line-through;color:var(--mute)}}
.cnt{{float:right;font-size:.85rem;color:var(--mute)}}
.res li{{display:flex;flex-direction:column;padding:8px 0;border-top:1px solid var(--line)}}
.res li:first-child{{border-top:0}}
.res a{{font-weight:800;color:var(--c)}}
.res span{{color:var(--mute);font-size:.9rem}}
.dots{{list-style:disc;padding-left:1.2em;margin:0 0 8px}}
footer{{color:var(--mute);font-size:.85rem;padding-bottom:32px}}
.month{{transition:transform .2s}}
@media (min-width:1024px){{
  #months{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}}
  #months .month{{border:1px solid var(--line);border-radius:10px;padding:12px 14px;margin:0}}
  #months .month.cur{{margin:0}}
  #months .month:hover{{transform:translateY(-2px)}}
}}
{pagekit.layout_css("grid")}</style>
</head>
<body>
<header><div class="wrap">
  <a class="back" href="../">&larr; {e(back)}</a>
  <h1>{e(p["title"])}</h1>
  <p class="km" lang="km">{e(p["title_km"])}</p>
  <div class="stats">
    <div><b>{e(p["level"])}</b><span>Now</span></div>
    <div><b>{p["hours_per_day"]:g} h</b><span>Every day</span></div>
    <div><b>{p["months_total"]}</b><span>Months</span></div>
    <div><b>{e(p["target"].replace("Band ", ""))}</b><span>Target band</span></div>
  </div>
  <p class="today" id="today">Starts {e(p["start"])}.</p>
</div></header>
<main class="wrap">
  <section class="honest wide"><h2>An honest word</h2><p>{e(p["honest"])}</p></section>
  <section class="wide"><h2>1. Six-month roadmap</h2>
    <ol id="months">
{months}    </ol>
  </section>
  <section><h2>2. Every day: {minutes // 60} hours</h2>
    <table>
      <thead><tr><th scope="col">Time</th><th scope="col">Skill</th><th scope="col">What to do</th></tr></thead>
{daily}    </table>
    <p class="note">Six days a week. {e(p["rest_day"])}: {e(p["sunday"])}</p>
    <p class="note"><b>{e(p["rule"])}</b></p>
  </section>
  <section><h2>3. This week <span class="cnt" id="wcnt">0/{len(p["weekly"])}</span></h2>
    <ul>
{weekly}    </ul>
    <p class="note">Ticks are saved on this phone and reset every Monday.</p>
  </section>
  <section><h2>4. Where to study</h2>
    <ul class="res">
{res}    </ul>
  </section>
  <section><h2>5. Day 1 lesson</h2>
    <p><b>10 words</b></p>
    <table>
      <thead><tr><th scope="col">English</th><th scope="col">Khmer</th></tr></thead>
{words}    </table>
    <p><b>Grammar: {e(p["day1"]["grammar"])}</b></p>
    <ul class="dots">{lines}</ul>
    <p class="note">{e(p["day1"]["speaking"])}</p>
  </section>
  <section><h2>6. Your AI teacher</h2>
    <p>Ask Claude to:</p>
    <ul class="dots">{teacher}</ul>
  </section>
  <section><h2>7. The road to {e(p["target"])}</h2>
    <p class="note">After the 6 months, keep 2 hours a day:</p>
    <table>
      <thead><tr><th scope="col">When</th><th scope="col">Band and what to do</th></tr></thead>
{road}    </table>
  </section>
  <section><h2>8. Your test</h2>
    <p><b>{e(p["exam"])}</b>. Why: {e(p.get("reason", ""))}.</p>
    <p class="note">{e(p.get("exam_why", ""))}</p>
  </section>
</main>
<footer class="wrap"><p>The Telegram bot sends today's IELTS plan every morning. Write /ielts in the group to see it any time.</p></footer>
<script>
(function(){{
  var start=new Date('{e(p["start"])}T00:00:00'), now=new Date(); now.setHours(0,0,0,0);
  var days=Math.round((now-start)/864e5), el=document.getElementById('today');
  if(days>=0){{
    var study=0; for(var i=0;i<=days;i++){{var x=new Date(start);x.setDate(x.getDate()+i);if(x.getDay()!==0)study++;}}
    var m=Math.min({p["months_total"]},Math.floor(days/30)+1);
    var cur=document.querySelector('.month[data-n="'+m+'"]'); if(cur)cur.classList.add('cur');
    el.textContent=now.getDay()===0?'Month '+m+' of {p["months_total"]}. Sunday: light review or rest.':'Month '+m+' of {p["months_total"]}, study day '+study+'.';
  }}
  function pad(n){{return (n<10?'0':'')+n;}}
  var t=new Date(Date.UTC(now.getFullYear(),now.getMonth(),now.getDate())), dn=t.getUTCDay()||7; t.setUTCDate(t.getUTCDate()+4-dn);
  var y0=new Date(Date.UTC(t.getUTCFullYear(),0,1)), wk=t.getUTCFullYear()+'-W'+pad(Math.ceil(((t-y0)/864e5+1)/7));
  var box=[].slice.call(document.querySelectorAll('[data-w]')), cnt=document.getElementById('wcnt');
  function k(b){{return 'ielts:'+wk+':'+b.dataset.w;}}
  function count(){{cnt.textContent=box.filter(function(b){{return b.checked;}}).length+'/'+box.length;}}
  box.forEach(function(b){{
    try{{b.checked=localStorage.getItem(k(b))==='1';}}catch(_){{}}
    b.addEventListener('change',function(){{try{{localStorage.setItem(k(b),b.checked?'1':'0');}}catch(_){{}}count();}});
  }});
  count();
}})();
</script>
</body>
</html>
'''
    io.open(os.path.join(d, 'index.html'), 'w', encoding='utf-8', newline='\n').write(page)
    meta = {'title': p['title'], 'title_km': p['title_km'], 'description': p['description'], 'order': p.get('order', 0),
            'meta': f'{p["months_total"]} months, {p["hours_per_day"]:g} hours a day'}
    io.open(os.path.join(d, 'page.json'), 'w', encoding='utf-8', newline='\n').write(json.dumps(meta, ensure_ascii=False, indent=1) + '\n')
    print(f'{rel}/index.html: {len(p["months"])} months, {minutes} minutes a day')


if __name__ == '__main__':
    main()
