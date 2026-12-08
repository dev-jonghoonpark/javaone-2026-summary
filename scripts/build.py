"""Build the static GitHub Pages site from summaries/*.md into docs/."""
import html
import json
import re
import shutil
from pathlib import Path

import markdown
import yaml

ROOT = Path(__file__).resolve().parent.parent
SUMMARIES = ROOT / "summaries"
OUT = ROOT / "docs"
PLAYLIST = "https://www.youtube.com/playlist?list=PLX8CzqL3ArzUMVSzm-z_-if8BIB55EGl4"

CATEGORIES = {
    "keynote": "키노트 · 커뮤니티",
    "ai": "AI · LLM · 에이전트",
    "language": "언어 · API",
    "runtime": "런타임 · 성능 · 메모리",
    "observability": "관측 · 트러블슈팅",
    "security": "보안",
    "tools": "도구 · 생태계",
    "case-study": "기업 사례",
}
TYPES = {"talk": "세션", "podcast": "팟캐스트", "keynote": "키노트", "other": "기타"}

TS_RE = re.compile(r"\[(?:(\d{1,2}):)?(\d{1,2}):(\d{2})\]")


def load(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        raise ValueError(f"front matter missing: {path.name}")
    meta = yaml.safe_load(m.group(1))
    meta["body"] = m.group(2)
    meta["stem"] = path.stem
    meta["index"] = int(meta["index"])
    return meta


def load_info():
    return json.loads((ROOT / "data" / "videos.json").read_text(encoding="utf-8"))


def fmt_dur(sec):
    sec = int(sec or 0)
    h, m = divmod(sec // 60, 60)
    return f"{h}시간 {m}분" if h else f"{m}분"


def link_timestamps(body, vid):
    def repl(m):
        h, mi, s = int(m.group(1) or 0), int(m.group(2)), int(m.group(3))
        t = h * 3600 + mi * 60 + s
        label = m.group(0)[1:-1]
        return f'<a class="ts" href="https://www.youtube.com/watch?v={vid}&t={t}s" target="_blank" rel="noopener">{label}</a>'

    return TS_RE.sub(repl, body)


def esc(s):
    return html.escape(str(s or ""), quote=True)


CSS = """
:root{--bg:#fbfaf8;--fg:#1d1d1f;--muted:#6b6b70;--card:#fff;--line:#e7e4df;--accent:#c74634;--accent2:#1f6feb;--chip:#f2efe9}
@media (prefers-color-scheme:dark){:root{--bg:#121214;--fg:#ececef;--muted:#9a9aa2;--card:#1b1b1f;--line:#2c2c33;--accent:#ff7a5c;--accent2:#6aa7ff;--chip:#26262c}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.7 -apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Pretendard","Noto Sans KR",sans-serif;word-break:keep-all}
a{color:var(--accent2);text-decoration:none}a:hover{text-decoration:underline}
.wrap{max-width:1180px;margin:0 auto;padding:0 20px}
header.hero{padding:56px 0 28px;border-bottom:1px solid var(--line)}
.hero .kicker{color:var(--accent);font-weight:700;letter-spacing:.08em;font-size:13px;text-transform:uppercase}
.hero h1{font-size:40px;line-height:1.2;margin:8px 0 12px}
.hero p{color:var(--muted);max-width:760px;margin:0}
.stats{display:flex;gap:28px;margin-top:20px;flex-wrap:wrap}
.stats b{display:block;font-size:26px;color:var(--fg)}.stats span{color:var(--muted);font-size:13px}
.controls{position:sticky;top:0;z-index:5;background:var(--bg);padding:14px 0;border-bottom:1px solid var(--line)}
.controls input{width:100%;padding:10px 14px;border:1px solid var(--line);border-radius:10px;background:var(--card);color:var(--fg);font-size:15px}
.filters{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.filters button{border:1px solid var(--line);background:var(--card);color:var(--fg);padding:5px 12px;border-radius:999px;cursor:pointer;font-size:13px}
.filters button.on{background:var(--fg);color:var(--bg);border-color:var(--fg)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:18px;padding:22px 0 60px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden;display:flex;flex-direction:column;color:inherit}
.card:hover{text-decoration:none;border-color:var(--accent);transform:translateY(-2px);transition:.15s}
.thumb{aspect-ratio:16/9;background:#000 center/cover no-repeat;position:relative}
.thumb .dur{position:absolute;right:8px;bottom:8px;background:rgba(0,0,0,.75);color:#fff;font-size:12px;padding:1px 6px;border-radius:4px}
.thumb .num{position:absolute;left:8px;top:8px;background:var(--accent);color:#fff;font-size:12px;font-weight:700;padding:1px 7px;border-radius:4px}
.cbody{padding:14px 16px 16px;display:flex;flex-direction:column;gap:6px;flex:1}
.cbody h3{margin:0;font-size:17px;line-height:1.4}
.cbody .en{color:var(--muted);font-size:13px;line-height:1.4}
.cbody .tldr{font-size:14px;margin:4px 0 0}
.meta{color:var(--muted);font-size:12.5px}
.chips{display:flex;flex-wrap:wrap;gap:5px;margin-top:auto;padding-top:8px}
.chip{background:var(--chip);border-radius:6px;padding:1px 7px;font-size:12px;color:var(--muted)}
.chip.cat{color:var(--accent);font-weight:600}
.section-title{margin:36px 0 0;font-size:22px}
article{max-width:860px;margin:0 auto;padding:28px 20px 80px}
article .crumb{font-size:14px}
article h1{font-size:30px;line-height:1.3;margin:14px 0 4px}
article .sub{color:var(--muted);margin:0 0 14px}
.video{aspect-ratio:16/9;width:100%;border:0;border-radius:12px;background:#000;margin:18px 0}
.tldrbox{border-left:4px solid var(--accent);background:var(--card);padding:12px 16px;border-radius:0 10px 10px 0;margin:14px 0}
article h2{margin-top:36px;padding-bottom:6px;border-bottom:1px solid var(--line);font-size:22px}
article h3{margin-top:24px;font-size:18px}
a.ts{font-family:ui-monospace,Menlo,monospace;font-size:.82em;background:var(--chip);padding:1px 6px;border-radius:5px;margin-left:4px}
code{font-family:ui-monospace,Menlo,monospace;background:var(--chip);padding:1px 5px;border-radius:4px;font-size:.9em}
blockquote{margin:0;padding:4px 16px;border-left:3px solid var(--line);color:var(--muted)}
.pager{display:flex;justify-content:space-between;gap:12px;margin-top:48px;font-size:14px}
.pager a{flex:1;border:1px solid var(--line);border-radius:10px;padding:10px 14px;background:var(--card)}
.pager .r{text-align:right}
footer{border-top:1px solid var(--line);color:var(--muted);font-size:13px;padding:24px 0 40px}
.hidden{display:none!important}
.overview{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:6px 26px 18px;margin-top:24px}
.overview h2{font-size:20px}
article img{max-width:100%;height:auto;border-radius:10px;border:1px solid var(--line);display:block;margin:14px auto 4px}
article pre{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px;overflow-x:auto;font-size:13.5px;line-height:1.55}
article pre code{background:none;padding:0}
article table{border-collapse:collapse;width:100%;font-size:14px;margin:12px 0}
article th,article td{border:1px solid var(--line);padding:6px 10px;text-align:left}
article th{background:var(--chip)}
.toc{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:8px 16px;margin:16px 0;font-size:14px}
.toc summary{cursor:pointer;font-weight:600}
.toc ul{margin:6px 0;padding-left:18px}
.toc a.ts{display:none}
.hero .overview p{color:var(--fg);max-width:none;margin:0 0 12px;font-size:15px}
"""

JS = """
const q=document.getElementById('q'),btns=[...document.querySelectorAll('.filters button')],cards=[...document.querySelectorAll('.card')];
let cat='all';
function apply(){const t=q.value.trim().toLowerCase();let n=0;cards.forEach(c=>{const ok=(cat==='all'||c.dataset.cat===cat)&&(!t||c.dataset.search.includes(t));c.classList.toggle('hidden',!ok);if(ok)n++});document.getElementById('count').textContent=n+'개 영상';}
btns.forEach(b=>b.onclick=()=>{btns.forEach(x=>x.classList.remove('on'));b.classList.add('on');cat=b.dataset.cat;apply()});
q.oninput=apply;apply();
"""


def page(title, body, desc="", depth=0):
    pre = "../" * depth
    return f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>☕</text></svg>">
<link rel="stylesheet" href="{pre}style.css"></head><body>
{body}
<footer><div class="wrap">JavaOne 2026 세션 요약 · 원본 영상: <a href="{PLAYLIST}">Java YouTube 재생목록</a> · 정리글은 자동 자막과 발표 슬라이드를 바탕으로 작성되어 부정확할 수 있습니다.</div></footer>
</body></html>"""


def build():
    md = markdown.Markdown(extensions=["fenced_code", "tables", "sane_lists", "toc"], extension_configs={"toc": {"toc_depth": "2"}})
    info = load_info()
    talks = sorted((load(p) for p in SUMMARIES.glob("*.md")), key=lambda t: t["index"])
    for t in talks:
        t["duration"] = info.get(t["id"], {}).get("duration", 0)
        t["slug"] = f"{t['index']:02d}-{t['id']}"
        if t.get("category") not in CATEGORIES:
            raise ValueError(f"bad category {t.get('category')} in {t['stem']}")

    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "talks").mkdir(parents=True)
    (OUT / "style.css").write_text(CSS, encoding="utf-8")
    (OUT / ".nojekyll").write_text("")
    if (ROOT / "slides").exists():
        shutil.copytree(ROOT / "slides", OUT / "slides")

    # talk pages
    for i, t in enumerate(talks):
        md.reset()
        body_html = md.convert(link_timestamps(t["body"], t["id"]))
        body_html = body_html.replace("<img ", '<img loading="lazy" ')
        toc = md.toc if md.toc_tokens and len(md.toc_tokens) > 3 else ""
        toc_html = f'<details class="toc" open><summary>목차</summary>{toc}</details>' if toc else ""
        prev_t = talks[i - 1] if i > 0 else None
        next_t = talks[i + 1] if i + 1 < len(talks) else None
        pager = '<nav class="pager">'
        pager += f'<a href="{prev_t["slug"]}.html">← {esc(prev_t["title_ko"])}</a>' if prev_t else "<span></span>"
        pager += f'<a class="r" href="{next_t["slug"]}.html">{esc(next_t["title_ko"])} →</a>' if next_t else "<span></span>"
        pager += "</nav>"
        tags = "".join(f'<span class="chip">{esc(x)}</span>' for x in t.get("tags") or [])
        art = f"""<article>
<div class="crumb"><a href="../index.html">← JavaOne 2026 요약</a></div>
<h1>{esc(t['title_ko'])}</h1>
<p class="sub">{esc(t['title'])}</p>
<div class="meta">{esc(', '.join(t.get('speakers') or []))} · {TYPES.get(t.get('type'), '')} · {fmt_dur(t['duration'])}</div>
<div class="chips"><span class="chip cat">{CATEGORIES[t['category']]}</span>{tags}</div>
<iframe class="video" src="https://www.youtube-nocookie.com/embed/{t['id']}" title="{esc(t['title'])}" allow="accelerometer; encrypted-media; picture-in-picture" allowfullscreen loading="lazy" referrerpolicy="strict-origin-when-cross-origin"></iframe>
<div class="tldrbox"><b>TL;DR</b> {esc(t['tldr'])}</div>
{toc_html}
{body_html}
{pager}
</article>"""
        (OUT / "talks" / f"{t['slug']}.html").write_text(
            page(f"{t['title_ko']} | JavaOne 2026 요약", art, t["tldr"], depth=1), encoding="utf-8"
        )

    # index
    total_sec = sum(t["duration"] for t in talks)
    buttons = '<button class="on" data-cat="all">전체</button>' + "".join(
        f'<button data-cat="{k}">{v} ({sum(1 for t in talks if t["category"] == k)})</button>'
        for k, v in CATEGORIES.items()
        if any(t["category"] == k for t in talks)
    )
    cards = []
    for t in talks:
        search = " ".join(
            [t["title"], t["title_ko"], t["tldr"], " ".join(t.get("speakers") or []), " ".join(t.get("tags") or [])]
        ).lower()
        tags = "".join(f'<span class="chip">{esc(x)}</span>' for x in (t.get("tags") or [])[:4])
        cards.append(f"""<a class="card" href="talks/{t['slug']}.html" data-cat="{t['category']}" data-search="{esc(search)}">
<div class="thumb" style="background-image:url(https://i.ytimg.com/vi/{t['id']}/hqdefault.jpg)"><span class="num">#{t['index']:02d}</span><span class="dur">{fmt_dur(t['duration'])}</span></div>
<div class="cbody"><h3>{esc(t['title_ko'])}</h3><div class="en">{esc(t['title'])}</div>
<div class="meta">{esc(', '.join(t.get('speakers') or []))} · {TYPES.get(t.get('type'), '')}</div>
<p class="tldr">{esc(t['tldr'])}</p>
<div class="chips"><span class="chip cat">{CATEGORIES[t['category']]}</span>{tags}</div></div></a>""")

    overview_html = ""
    ov = ROOT / "OVERVIEW.md"
    if ov.exists():
        md.reset()
        overview_html = f'<section class="overview">{md.convert(ov.read_text(encoding="utf-8"))}</section>'

    body = f"""<header class="hero"><div class="wrap">
<div class="kicker">JavaOne 2026 · Redwood City, CA · 2026년 3월 17–19일</div>
<h1>JavaOne 2026 세션 요약</h1>
<p>Java 공식 YouTube 재생목록에 올라온 JavaOne 2026 키노트·세션·Inside Java Podcast 영상 {len(talks)}개를 한국어로 정리했습니다. 자막 전문과 발표 슬라이드·데모 화면을 바탕으로 코드, 수치, Q&A까지 발표 흐름대로 옮겼습니다. 각 페이지의 타임스탬프를 누르면 영상의 해당 지점으로 이동합니다.</p>
<div class="stats"><div><b>{len(talks)}</b><span>영상</span></div><div><b>{round(total_sec/3600)}시간</b><span>총 재생 시간</span></div><div><b>{len({c for t in talks for c in [t['category']]})}</b><span>주제 분류</span></div></div>
{overview_html}
</div></header>
<div class="controls"><div class="wrap"><input id="q" type="search" placeholder="제목, 발표자, 태그로 검색 (예: Valhalla, Netflix, JFR, MCP)">
<div class="filters">{buttons}</div></div></div>
<main class="wrap"><div class="meta" id="count" style="margin-top:14px"></div><div class="grid">{''.join(cards)}</div></main>
<script>{JS}</script>"""
    (OUT / "index.html").write_text(
        page("JavaOne 2026 세션 요약", body, f"JavaOne 2026 영상 {len(talks)}개 한국어 요약"), encoding="utf-8"
    )
    print(f"built {len(talks)} talks -> {OUT}")


if __name__ == "__main__":
    build()
