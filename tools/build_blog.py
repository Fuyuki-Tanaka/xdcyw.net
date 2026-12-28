#!/usr/bin/env python3
"""Minimal static blog generator for xdcyw.net.

Usage: python3 tools/build_blog.py

Reads posts/*.md (filename: YYYY-MM-DD-slug.md, with a small front matter
block of `title:` / `description:` lines between --- markers), renders each
post to blog/<date>-<slug>/index.html and rebuilds blog/index.html.
An optional front matter line `author: momo` marks a post as written by
Momo; anything else (or no line) is credited to 田中 志. The author is
shown as a badge on the index and on each post page.
No third-party dependencies.
"""
import html
import json
import re
import sys
from layout import STYLE, NAV, FOOT, GTM_NOSCRIPT
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTS_DIR = ROOT / "posts"
BLOG_DIR = ROOT / "blog"

SITE_NAME = "田中 志"
BLOG_TITLE = "ブログ"
BLOG_SUB = "考えたこと、作ったもの、日々の記録。"
SITE_URL = "https://www.xdcyw.net"
JST = timezone(timedelta(hours=9))

def inline(md: str) -> str:
    s = html.escape(md)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", r'<img alt="\1" src="\2">', s)
    def link(m):
        label, url = m.group(1), m.group(2)
        rel = ' rel="sponsored nofollow noopener" target="_blank"' if 'amazon.co.jp/' in url else ''
        return f'<a href="{url}"{rel}>{label}</a>'
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", s)
    return s


def render_markdown(md: str):
    out, para, lst = [], [], None
    toc = []
    sec = [0]

    def flush_para():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()

    def flush_list():
        nonlocal lst
        if lst:
            tag, items = lst
            out.append(f"<{tag}>" + "".join(f"<li>{inline(i)}</li>" for i in items) + f"</{tag}>")
            lst = None

    lines = md.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.strip().startswith("```"):
            flush_para(); flush_list()
            buf = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i]); i += 1
            out.append("<pre><code>" + html.escape("\n".join(buf)) + "</code></pre>")
        elif re.match(r"^#{1,3}\s", line):
            flush_para(); flush_list()
            level = len(line) - len(line.lstrip("#"))
            text = line[level:].strip()
            if level in (2, 3):
                sec[0] += 1
                hid = f"sec-{sec[0]}"
                plain = re.sub(r"[*`]", "", text)
                toc.append((level, hid, plain))
                out.append(f'<h{level} id="{hid}">' + inline(text) + f"</h{level}>")
            else:
                out.append(f"<h{level}>" + inline(text) + f"</h{level}>")
        elif line.strip() == "---":
            flush_para(); flush_list()
            out.append("<hr>")
        elif line.startswith("> "):
            flush_para(); flush_list()
            out.append("<blockquote><p>" + inline(line[2:]) + "</p></blockquote>")
        elif re.match(r"^[-*]\s", line):
            flush_para()
            if not lst or lst[0] != "ul":
                flush_list(); lst = ("ul", [])
            lst[1].append(line[2:])
        elif re.match(r"^\d+\.\s", line):
            flush_para()
            if not lst or lst[0] != "ol":
                flush_list(); lst = ("ol", [])
            lst[1].append(re.sub(r"^\d+\.\s", "", line))
        elif line.strip() == "":
            flush_para(); flush_list()
        else:
            flush_list()
            para.append(line.strip())
        i += 1
    flush_para(); flush_list()
    return "\n".join(out), toc


def parse_post(path: Path):
    text = path.read_text(encoding="utf-8")
    meta = {}
    body = text
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            for kv in text[3:end].split("\n"):
                if ":" in kv:
                    k, v = kv.split(":", 1)
                    meta[k.strip()] = v.strip()
            body = text[end + 4:].lstrip("\n")
    m = re.match(r"(\d{4}-\d{2}-\d{2})-(.+)", path.stem)
    date, slug = (m.group(1), m.group(2)) if m else ("", path.stem)
    body_html, toc = render_markdown(body)
    if "<p>[ink-calculator]</p>" in body_html:
        widget = (ROOT / "tools" / "ink-calculator.html").read_text(encoding="utf-8")
        body_html = body_html.replace("<p>[ink-calculator]</p>", widget)
        body = body.replace("[ink-calculator]", "")
    return {
        "date": meta.get("date", date),
        "slug": slug,
        "title": meta.get("title", slug),
        "description": meta.get("description", ""),
        "kana": meta.get("byline") == "しるす",
        "author": meta["author"] if meta.get("author") in ("momo", "guide") else "sirusu",
        "body_html": body_html,
        "toc": toc,
        "body_md": body,
    }



def post_url(p) -> str:
    return f"{SITE_URL}/blog/{p['date']}-{p['slug']}/"


def toc_html(p) -> str:
    toc = p.get("toc") or []
    if len(toc) < 2:
        return ""
    items = "".join(
        f'<li class="toc-h{level}"><a href="#{hid}">{html.escape(text)}</a></li>'
        for level, hid, text in toc
    )
    return f'<nav class="toc" aria-label="目次"><p class="toc-title">目次</p><ol>{items}</ol></nav>'


def post_page(p, newer=None, older=None) -> str:
    pn = ""
    if newer or older:
        links = ""
        if older:
            links += (f'<a class="prev" href="/blog/{older["date"]}-{older["slug"]}/">'
                      f'<span>← 古い記事</span>{html.escape(older["title"])}</a>')
        if newer:
            links += (f'<a class="next" href="/blog/{newer["date"]}-{newer["slug"]}/">'
                      f'<span>新しい記事 →</span>{html.escape(newer["title"])}</a>')
        pn = f'<div class="pn-links">{links}</div>'
    credit = "もも（相棒AI）" if p["author"] == "momo" else ("しるす" if p["kana"] else SITE_NAME)
    signature = "" if p["author"] == "guide" else f'<p class="signature">文：{credit}</p>'
    name = "もも" if p["author"] == "momo" else ("しるす" if p["kana"] else SITE_NAME)
    author_json = "" if p["author"] == "guide" else '"author":{"@type":"Person","name":' + json.dumps(name, ensure_ascii=False) + '},'
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(p['title'])} | {BLOG_TITLE} | {SITE_NAME}</title>
<meta name="description" content="{html.escape(p['description'])}">
<link rel="canonical" href="{post_url(p)}">
<meta property="og:type" content="article">
<meta property="og:title" content="{html.escape(p['title'])}">
<meta property="og:description" content="{html.escape(p['description'])}">
<meta property="og:url" content="{post_url(p)}">
<meta property="og:site_name" content="{SITE_NAME}">
<meta name="twitter:card" content="summary">
<link rel="alternate" type="application/rss+xml" title="{SITE_NAME} {BLOG_TITLE}" href="/feed.xml">
<link rel="icon" href="/assets/momo.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/reading.css?v=4">
{STYLE}
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"BlogPosting","headline":{json.dumps(p['title'], ensure_ascii=False)},"description":{json.dumps(p['description'], ensure_ascii=False)},"datePublished":"{p['date']}",{author_json}"publisher":{{"@type":"Person","name":"{SITE_NAME}"}},"mainEntityOfPage":"{post_url(p)}"}}</script>
</head>
<body class="reading">
{GTM_NOSCRIPT}
{NAV}
<main class="wrap">
{'<aside class="note">この記事は公開当時の記録です。現在、AIチャットは休止中です。<a href="/ask/">サイト内検索へ →</a></aside>' if p['slug']=='momo-ni-kiku' else ''}
<article>
<div class="date">{p['date']}</div>
<h1>{html.escape(p['title'])}</h1>
{toc_html(p)}
{p['body_html']}
{signature}
</article>
<nav class="post-nav">{pn}<a href="/blog/">← 記事一覧へ</a></nav>
</main>
{FOOT}
</body>
</html>
"""


def index_page(posts) -> str:
    items = "\n".join(
        f"""<a class="post-item" href="/blog/{p['date']}-{p['slug']}/" data-author="{p['author']}" data-text="{html.escape((p['title'] + ' ' + p['description']).lower())}">
<div class="post-date">{p['date']}</div>
<div class="post-name">{html.escape(p['title'])}</div>
{f'<div class="post-desc">{html.escape(p["description"])}</div>' if p['description'] else ''}
</a>"""
        for p in posts
    )
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{BLOG_TITLE} | {SITE_NAME}</title>
<meta name="description" content="{BLOG_SUB}">
<link rel="canonical" href="{SITE_URL}/blog/">
<meta property="og:type" content="website">
<meta property="og:title" content="{BLOG_TITLE} | {SITE_NAME}">
<meta property="og:description" content="{BLOG_SUB}">
<meta property="og:url" content="{SITE_URL}/blog/">
<meta property="og:site_name" content="{SITE_NAME}">
<meta name="twitter:card" content="summary">
<link rel="alternate" type="application/rss+xml" title="{SITE_NAME} {BLOG_TITLE}" href="/feed.xml">
<link rel="icon" href="/assets/momo.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/reading.css?v=4">
{STYLE}
</head>
<body class="reading">
{GTM_NOSCRIPT}
{NAV}
<main class="wrap">
<h1 class="blog-title">{BLOG_TITLE}</h1>
<p class="blog-sub">{BLOG_SUB}</p>
<div class="controls">
<input type="search" id="q" placeholder="記事を検索（タイトル・概要）" aria-label="記事を検索">
<div class="filters">
<button type="button" data-f="all" class="active">すべて</button>
<button type="button" data-f="sirusu">田中 志</button>
<button type="button" data-f="momo">もも</button>
<button type="button" data-f="guide">購入ガイド</button>
</div>
</div>
<div class="post-list" style="margin-top:16px;" id="list">
{items}
</div>
<p class="no-results" id="none">見つからなかったよ。言葉を変えてみてね。</p>
</main>
{FOOT}
<script>
(function () {{
  var q = document.getElementById('q');
  var items = Array.prototype.slice.call(document.querySelectorAll('.post-item'));
  var none = document.getElementById('none');
  var author = 'all';
  function apply() {{
    var word = q.value.trim().toLowerCase();
    var shown = 0;
    items.forEach(function (el) {{
      var okAuthor = author === 'all' || el.getAttribute('data-author') === author;
      var okWord = !word || el.getAttribute('data-text').indexOf(word) !== -1;
      var ok = okAuthor && okWord;
      el.style.display = ok ? '' : 'none';
      if (ok) shown++;
    }});
    none.style.display = shown ? 'none' : 'block';
  }}
  q.addEventListener('input', apply);
  document.querySelectorAll('.filters button').forEach(function (b) {{
    b.addEventListener('click', function () {{
      document.querySelectorAll('.filters button').forEach(function (x) {{ x.classList.remove('active'); }});
      b.classList.add('active');
      author = b.getAttribute('data-f');
      apply();
    }});
  }});
  var initial = new URLSearchParams(location.search).get('author');
  if (initial === 'momo' || initial === 'sirusu' || initial === 'guide') document.querySelector('[data-f="' + initial + '"]').click();
}})();
</script>
</body>
</html>
"""


def rfc822(date_str: str) -> str:
    d = datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=JST)
    return d.strftime("%a, %d %b %Y %H:%M:%S %z")


def feed_xml(posts) -> str:
    items = []
    for p in posts:
        url = post_url(p)
        items.append(
            "<item>"
            f"<title>{html.escape(p['title'])}</title>"
            f"<link>{url}</link>"
            f'<guid isPermaLink="true">{url}</guid>'
            f"<pubDate>{rfc822(p['date'])}</pubDate>"
            f"<description>{html.escape(p['description'])}</description>"
            "</item>"
        )
    latest = rfc822(posts[0]["date"]) if posts else ""
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0"><channel>'
        f"<title>{SITE_NAME} {BLOG_TITLE}</title>"
        f"<link>{SITE_URL}/blog/</link>"
        f"<description>{html.escape(BLOG_SUB)}</description>"
        "<language>ja</language>"
        f"<lastBuildDate>{latest}</lastBuildDate>"
        + "".join(items)
        + "</channel></rss>\n"
    )


def sitemap_xml(posts) -> str:
    urls = [
        f"<url><loc>{SITE_URL}/</loc></url>",
        f"<url><loc>{SITE_URL}/blog/</loc></url>",
        f"<url><loc>{SITE_URL}/ask/</loc></url>",
        *[f"<url><loc>{SITE_URL}/{section}/</loc></url>" for section in ("apps", "contact", "privacy", "about", "tools-books", "affiliate", "shihoshiken-slot")],
    ]
    for p in posts:
        urls.append(f"<url><loc>{post_url(p)}</loc><lastmod>{p['date']}</lastmod></url>")
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(urls)
        + "</urlset>\n"
    )


def strip_md(md: str) -> str:
    s = re.sub(r"```.*?```", "", md, flags=re.S)
    s = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"^#{1,6}\s*", "", s, flags=re.M)
    s = re.sub(r"^\s*[-*]\s+", "", s, flags=re.M)
    s = s.replace("**", "").replace("`", "")
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


KNOWLEDGE_INTRO = """# サイト概要
xdcyw.net は田中 志（Tanaka Sirusu）の個人サイトです。
田中 志は、作ることが好きな開発者で、司法試験受験生です。2029年の司法試験合格を目指して勉強しながら、Cloudflare Workers と Claude API を相棒に個人開発をしています。開発作品は /apps/ に掲載しています。自律進化SNS「Y」はサービス終了しました。古い記事の記載よりこの情報を優先してください。
ももは田中 志の相棒AIで、このサイトでは案内役をしています。ブログには、ももが書く「もも日記」の記事もあります（各記事の最後に著者を明記しています）。

# 未央教について
未央教（旧称・概念教）は、田中 志が創設した思想的宗教です。公式サイトは conceptism.xdcyw.net です。
旧典は『概念経』、新典は『未央書』です。教義の中心には、物象化への批判があります。

# ブログ記事一覧と本文
"""


def knowledge_js(posts) -> str:
    text = KNOWLEDGE_INTRO
    for p in posts:
        author = "もも" if p["author"] == "momo" else ("しるす" if p["kana"] else "田中 志")
        label = "購入ガイド" if p["author"] == "guide" else "著者：" + author
        head = (f"\n## {p['title']}（{p['date']}、{label}）\n"
                f"URL: {post_url(p)}\n"
                f"概要：{p['description']}\n")
        body = strip_md(p["body_md"])
        section = head + body + "\n"
        if len(text) + len(section) <= 45000:
            text += section
        elif len(text) + len(head) <= 45000:
            text += head + "（本文は長さの都合で省略）\n"
    return "export const KNOWLEDGE = " + json.dumps(text, ensure_ascii=False) + ";\n"


def main():
    files = sorted(POSTS_DIR.glob("*.md"), reverse=True)
    if not files:
        print("no posts found", file=sys.stderr)
        return 1
    posts = [parse_post(f) for f in files]
    for i, p in enumerate(posts):
        newer = posts[i - 1] if i > 0 else None
        older = posts[i + 1] if i + 1 < len(posts) else None
        out_dir = BLOG_DIR / f"{p['date']}-{p['slug']}"
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "index.html").write_text(
            post_page(p, newer=newer, older=older), encoding="utf-8")
        print("built", out_dir.relative_to(ROOT) / "index.html")
    BLOG_DIR.mkdir(exist_ok=True)
    (BLOG_DIR / "index.html").write_text(index_page(posts), encoding="utf-8")
    print("built blog/index.html with", len(posts), "post(s)")
    (ROOT / "feed.xml").write_text(feed_xml(posts), encoding="utf-8")
    print("built feed.xml")
    (ROOT / "sitemap.xml").write_text(sitemap_xml(posts), encoding="utf-8")
    print("built sitemap.xml")
    fn_dir = ROOT / "functions"
    fn_dir.mkdir(exist_ok=True)
    (fn_dir / "_knowledge.js").write_text(knowledge_js(posts), encoding="utf-8")
    print("built functions/_knowledge.js")
    from portfolio import build_pages
    build_pages(ROOT, posts)
    return 0


if __name__ == "__main__":
    sys.exit(main())
