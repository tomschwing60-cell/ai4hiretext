#!/usr/bin/env python3
"""
Static archive generator for ai4hiretext.com (KGAIN AI Archive & Persona Lab for Heavy Iron Media).
Reads exported WordPress REST API JSON from ./export/ and builds the complete static site in ./site/.
"""
import html as html_mod
import json
import re
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path("/workspace/ai4hiretext")
EXPORT = ROOT / "export"
SRC = ROOT / "src"
SITE = ROOT / "site"

FONTS_HTML = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
    '<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600'
    '&family=IBM+Plex+Sans:wght@400;500;600&family=Space+Grotesk:wght@500;600;700&display=swap" rel="stylesheet">'
)

EXTRA_CSS = """
/* ===== Subpages: Articles, Category Archives, Search, 404 ===== */
.a4h .sub-hero { background: radial-gradient(900px 360px at 80% 0%, rgba(167,123,224,0.14), transparent 60%), radial-gradient(640px 300px at 10% 100%, rgba(254,159,56,0.10), transparent 65%), #0D1016; border-bottom: 1px solid var(--line); padding: 28px 0 24px; }
.a4h .crumbs { font-family: var(--mono); font-size: 11.5px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--dim); display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 12px; }
.a4h .crumbs a { color: var(--amber); }
.a4h .crumbs a:hover { color: var(--amber-2); text-decoration: underline; }
.a4h .sub-hero h1 { font-family: var(--display); font-weight: 700; font-size: clamp(28px, 3.2vw, 42px); line-height: 1.08; letter-spacing: -0.02em; color: var(--paper); max-width: 920px; }
.a4h .sub-meta { margin-top: 12px; display: flex; flex-wrap: wrap; gap: 10px 18px; align-items: center; font-family: var(--mono); font-size: 12px; letter-spacing: 0.06em; text-transform: uppercase; color: var(--muted); }
.a4h .cat-pills { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }
.a4h .cat-pill { font-family: var(--mono); font-size: 11px; letter-spacing: 0.06em; text-transform: uppercase; color: var(--amber); background: rgba(254,159,56,0.10); border: 1px solid rgba(254,159,56,0.32); padding: 4px 10px; border-radius: 3px; }
.a4h .cat-pill:hover { background: rgba(254,159,56,0.20); color: var(--amber-2); }

/* Article body */
.a4h .article-card { background: var(--panel); border: 1px solid var(--line); border-radius: 6px; padding: 32px 36px; }
.a4h .article-featured { margin-bottom: 26px; border-radius: 4px; overflow: hidden; border: 1px solid var(--line); background: #05070A; }
.a4h .article-featured img { width: 100%; height: auto; max-height: 520px; object-fit: cover; }
.a4h .article-body { color: #E2DFD7; font-size: 17px; line-height: 1.75; overflow-wrap: anywhere; }
.a4h .article-body > * + * { margin-top: 1.15em; }
.a4h .article-body h1, .a4h .article-body h2, .a4h .article-body h3, .a4h .article-body h4 { font-family: var(--display); color: var(--paper); line-height: 1.2; letter-spacing: -0.015em; margin-top: 1.6em; margin-bottom: 0.5em; }
.a4h .article-body h2 { font-size: 26px; border-bottom: 1px solid var(--line); padding-bottom: 8px; }
.a4h .article-body h3 { font-size: 21px; color: var(--amber-2); }
.a4h .article-body h4 { font-size: 18px; }
.a4h .article-body a { color: var(--amber); text-decoration: underline; text-underline-offset: 3px; }
.a4h .article-body a:hover { color: var(--amber-2); }
.a4h .article-body strong, .a4h .article-body b { color: var(--paper); font-weight: 600; }
.a4h .article-body ul { list-style: disc; padding-left: 24px; }
.a4h .article-body ol { list-style: decimal; padding-left: 24px; }
.a4h .article-body li + li { margin-top: 0.45em; }
.a4h .article-body blockquote { border-left: 3px solid var(--amber); background: rgba(255,255,255,0.03); padding: 14px 20px; border-radius: 0 4px 4px 0; color: #D7D3CA; font-style: italic; }
.a4h .article-body pre { background: #090C10; border: 1px solid var(--line); border-radius: 4px; padding: 16px; overflow-x: auto; font-family: var(--mono); font-size: 13.5px; line-height: 1.55; color: #E8E4DC; }
.a4h .article-body code { font-family: var(--mono); font-size: 0.88em; background: rgba(255,255,255,0.07); padding: 2px 6px; border-radius: 3px; color: var(--amber-2); }
.a4h .article-body pre code { background: none; padding: 0; color: inherit; }
.a4h .article-body hr { border: 0; border-top: 1px solid var(--line); margin: 28px 0; }
.a4h .article-body img { max-width: 100%; height: auto; border-radius: 4px; border: 1px solid var(--line); margin: 12px auto; }
.a4h .article-body figure { margin: 20px 0; }
.a4h .article-body figcaption { font-family: var(--mono); font-size: 12px; color: var(--dim); text-align: center; margin-top: 8px; }
.a4h .article-body table { width: 100%; border-collapse: collapse; margin: 18px 0; font-size: 15px; }
.a4h .article-body th, .a4h .article-body td { border: 1px solid var(--line); padding: 10px 12px; text-align: left; }
.a4h .article-body th { background: var(--panel-2); color: var(--paper); font-family: var(--display); }
.a4h .article-body audio, .a4h .article-body video { width: 100%; margin: 14px 0; }
.a4h .article-body iframe { max-width: 100%; border-radius: 4px; }
.a4h .article-body .wp-block-columns { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 18px; }
.a4h .article-body .wp-block-gallery { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; }
.a4h .article-body .wp-block-button__link { display: inline-block; background: var(--amber); color: #0B0D10; font-family: var(--mono); font-weight: 600; font-size: 13px; text-transform: uppercase; letter-spacing: 0.06em; padding: 10px 18px; border-radius: 4px; text-decoration: none; }
.a4h .article-body .wp-block-button__link:hover { background: var(--amber-2); color: #0B0D10; }
.a4h .article-body .has-text-color { color: #E2DFD7 !important; }
.a4h .article-body .has-background { background: var(--panel-2) !important; padding: 16px 20px; border-radius: 4px; }

/* Prev / Next navigation */
.a4h .post-nav { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-top: 28px; }
.a4h .post-nav a { display: block; background: var(--panel); border: 1px solid var(--line); border-radius: 6px; padding: 16px 18px; transition: border-color 0.15s; }
.a4h .post-nav a:hover { border-color: var(--line-strong); }
.a4h .post-nav .pn-lbl { font-family: var(--mono); font-size: 11px; letter-spacing: 0.1em; text-transform: uppercase; color: var(--amber); display: block; margin-bottom: 6px; }
.a4h .post-nav .pn-title { font-family: var(--display); font-weight: 600; font-size: 16px; line-height: 1.3; color: var(--paper); }
.a4h .post-nav .pn-next { text-align: right; }

/* Category archive & search list */
.a4h .archive-list { display: grid; gap: 16px; }
.a4h .archive-item { display: grid; grid-template-columns: 180px minmax(0, 1fr); gap: 20px; background: var(--panel); border: 1px solid var(--line); border-radius: 6px; overflow: hidden; transition: border-color 0.15s; }
.a4h .archive-item.no-thumb { grid-template-columns: 1fr; }
.a4h .archive-item:hover { border-color: var(--line-strong); }
.a4h .archive-thumb { display: block; background: #05070A; min-height: 140px; }
.a4h .archive-thumb img { width: 100%; height: 100%; min-height: 140px; max-height: 180px; object-fit: cover; }
.a4h .archive-info { padding: 18px 20px; display: flex; flex-direction: column; justify-content: center; }
.a4h .archive-item:not(.no-thumb) .archive-info { padding-left: 0; }
.a4h .archive-meta { font-family: var(--mono); font-size: 11px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--dim); display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 6px; }
.a4h .archive-meta .cat { color: var(--amber); }
.a4h .archive-info h2 { font-family: var(--display); font-weight: 700; font-size: 20px; line-height: 1.25; margin-bottom: 8px; }
.a4h .archive-info h2 a:hover { color: var(--amber-2); }
.a4h .archive-info p { font-size: 14.5px; color: var(--muted); line-height: 1.55; margin-bottom: 10px; }
.a4h .archive-info .read { font-family: var(--mono); font-size: 11.5px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--amber); font-weight: 600; }
.a4h .search-status { font-family: var(--mono); font-size: 12.5px; letter-spacing: 0.06em; text-transform: uppercase; color: var(--muted); margin-bottom: 18px; }
.a4h .search-status strong { color: var(--amber); }
.a4h mark { background: rgba(254,159,56,0.24); color: var(--paper); padding: 0 3px; border-radius: 2px; }

/* 404 */
.a4h .notfound { background: var(--panel); border: 1px solid var(--line); border-radius: 6px; padding: 48px 36px; text-align: center; max-width: 720px; margin: 48px auto; }
.a4h .notfound .code { font-family: var(--mono); font-size: 13px; letter-spacing: 0.16em; text-transform: uppercase; color: var(--amber); margin-bottom: 10px; }
.a4h .notfound h1 { font-family: var(--display); font-size: 38px; line-height: 1.1; margin-bottom: 14px; }
.a4h .notfound p { color: var(--muted); margin-bottom: 24px; }
.a4h .notfound .search { max-width: 520px; margin: 0 auto 24px; }
.a4h .notfound .nf-links { display: flex; flex-wrap: wrap; justify-content: center; gap: 12px; }

@media (max-width: 700px) {
  .a4h .article-card { padding: 20px 18px; }
  .a4h .post-nav { grid-template-columns: 1fr; }
  .a4h .archive-item { grid-template-columns: 1fr; gap: 0; }
  .a4h .archive-item:not(.no-thumb) .archive-info { padding: 16px 18px; }
}
"""

def strip_tags(s: str) -> str:
    s = re.sub(r"<script[^>]*>.*?</script>", " ", s, flags=re.I | re.S)
    s = re.sub(r"<style[^>]*>.*?</style>", " ", s, flags=re.I | re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html_mod.unescape(s)
    return re.sub(r"\s+", " ", s).strip()

def fmt_date(iso: str) -> str:
    try:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        return dt.strftime("%b %-d, %Y")
    except Exception:
        return iso[:10]

def link_to_path(url: str) -> str:
    p = urlparse(url).path or "/"
    if not p.startswith("/"):
        p = "/" + p
    if not p.endswith("/"):
        p = p + "/"
    return p

def load_data():
    posts = json.loads((EXPORT / "posts.json").read_text())
    pages = json.loads((EXPORT / "pages.json").read_text())
    cats = json.loads((EXPORT / "categories.json").read_text())
    media_map = json.loads((EXPORT / "media_map.json").read_text())
    asset_map = json.loads((EXPORT / "asset_url_map.json").read_text())
    return posts, pages, cats, media_map, asset_map

WP_UPLOAD_RE = re.compile(
    r'https?://(?:i\d\.wp\.com/)?(?:ai4hiretext\.com|tomschwingarticles\.wordpress\.com)/(wp-content/uploads/[^"\'\s<>?]+)(?:\?[^"\'\s<>]*)?',
    re.I
)
SRCSET_RE = re.compile(r'\s(?:srcset|sizes)="[^"]*"', re.I)
INTERNAL_HREF_RE = re.compile(r'href="https?://(?:www\.)?ai4hiretext\.com(/[^"]*)"', re.I)
INTERNAL_ROOT_RE = re.compile(r'href="https?://(?:www\.)?ai4hiretext\.com"', re.I)

def rewrite_asset_url(url: str, asset_map: dict) -> str:
    if not url:
        return ""
    m = WP_UPLOAD_RE.search(url)
    if m:
        rel = m.group(1)
        mapped = asset_map.get(rel, rel)
        return "/assets/" + mapped
    return url

def clean_html_content(raw_html: str, asset_map: dict) -> str:
    out = SRCSET_RE.sub("", raw_html)
    def repl_upload(m):
        rel = m.group(1)
        mapped = asset_map.get(rel, rel)
        return "/assets/" + mapped
    out = WP_UPLOAD_RE.sub(repl_upload, out)
    out = INTERNAL_HREF_RE.sub(r'href="\1"', out)
    out = INTERNAL_ROOT_RE.sub('href="/"', out)
    return out

def extract_shell_parts(home_body: str):
    b = INTERNAL_HREF_RE.sub(r'href="\1"', home_body)
    b = INTERNAL_ROOT_RE.sub('href="/"', b)
    b = b.replace('action="/" method="get"', 'action="/search/" method="get"')
    b = b.replace('action="https://ai4hiretext.com/" method="get"', 'action="/search/" method="get"')

    hm = re.search(r'(<div class="netbar">.*?</header>)', b, re.S)
    header = hm.group(1)
    sub_header = (
        header
        .replace('href="#personas"', 'href="/#personas"')
        .replace('href="#archive"', 'href="/#archive"')
        .replace('href="#categories"', 'href="/#categories"')
    )

    sm = re.search(r'(<aside class="side"[^>]*>.*?</aside>)', b, re.S)
    sidebar = sm.group(1)

    fm = re.search(r'(<div class="facts">.*?</footer>)', b, re.S)
    footer = fm.group(1)

    return b, sub_header, sidebar, footer

def page_shell(title: str, desc: str, inner_html: str, extra_head: str = "", extra_script: str = "") -> str:
    t = html_mod.escape(title)
    d = html_mod.escape(desc[:200])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{t}</title>
<meta name="description" content="{d}">
{FONTS_HTML}
<link rel="stylesheet" href="/assets/styles.css">
{extra_head}
</head>
<body>
{inner_html}
{extra_script}
</body>
</html>
"""

def build():
    posts, pages, cats, media_map, asset_map = load_data()
    SITE.mkdir(parents=True, exist_ok=True)
    (SITE / "assets").mkdir(parents=True, exist_ok=True)

    # 1. Write shared stylesheet
    base_css = (SRC / "styles.css").read_text()
    full_css = "html, body { margin: 0; padding: 0; background: #0B0D10; }\n" + base_css + "\n" + EXTRA_CSS
    (SITE / "assets" / "styles.css").write_text(full_css)

    # 2. Prepare homepage images map -> /assets/wp-content/uploads/...
    home_img_rel = {
        "logo": "wp-content/uploads/2024/08/cropped-hiretextlogo.png",
        "labor": "wp-content/uploads/2026/09/image-1.jpeg",
        "ursa": "wp-content/uploads/2026/09/image-2.png",
        "fleek": "wp-content/uploads/2026/09/image.png",
        "evie": "wp-content/uploads/2026/09/image-1.png",
        "bubba": "wp-content/uploads/2024/09/bubbaclyde.jpeg",
        "winch": "wp-content/uploads/2025/12/winchester3o-1.jpg",
        "kalgal": "wp-content/uploads/2024/08/kalgalbest24.jpg",
        "friday": "wp-content/uploads/2026/01/countfriday.jpg",
        "gempro": "wp-content/uploads/2025/08/gemprocover.jpg",
        "airline": "wp-content/uploads/2026/09/image.jpeg",
        "bubbamine": "wp-content/uploads/2026/07/image-2.jpeg",
        "millwright": "wp-content/uploads/2026/07/image.jpeg",
        "persia": "wp-content/uploads/2026/07/ai4hiretext.com-6a4f868d7f19b.png",
        "gomer": "wp-content/uploads/2023/12/gomerreturns.jpg",
    }
    raw_body = (SRC / "body.html").read_text()
    for k, rel in home_img_rel.items():
        mapped = asset_map.get(rel, rel)
        raw_body = raw_body.replace("{{" + k + "}}", "/assets/" + mapped)
    assert "{{" not in raw_body, "Unresolved template placeholder in body.html"

    home_body, sub_header, sidebar, footer = extract_shell_parts(raw_body)

    # 3. Write Homepage /index.html with ?s= redirect support
    home_redirect_js = """<script>
(function(){
  var q = new URLSearchParams(window.location.search).get('s');
  if (q !== null && q.trim() !== '') {
    window.location.replace('/search/?s=' + encodeURIComponent(q));
  }
})();
</script>"""
    home_html = page_shell(
        "ai4hiretext.com | AI Archive & Persona Lab for Heavy Iron Media",
        "Custom Persona AI content by KGAIN, the Kalahari Galloway AI Network. Humans of heavy industry welcome. Over 10 million words served.",
        home_body,
        extra_script=home_redirect_js
    )
    (SITE / "index.html").write_text(home_html)

    cat_by_id = {c["id"]: c for c in cats}
    posts_sorted = sorted(posts, key=lambda p: p.get("date", ""), reverse=True)
    search_records = []

    # 4. Write all Post pages
    posts_written = 0
    for idx, p in enumerate(posts_sorted):
        path = link_to_path(p["link"])
        title_txt = strip_tags(p["title"]["rendered"])
        date_str = fmt_date(p.get("date", ""))
        date_iso = p.get("date", "")[:10]
        p_cats = [cat_by_id[cid] for cid in p.get("categories", []) if cid in cat_by_id]
        cat_names = [html_mod.unescape(c["name"]) for c in p_cats]
        pills_html = "".join(
            f'<a class="cat-pill" href="{link_to_path(c["link"])}">{html_mod.escape(html_mod.unescape(c["name"]))}</a>'
            for c in p_cats
        )

        body_html = clean_html_content(p["content"]["rendered"], asset_map)
        excerpt_txt = strip_tags(p.get("excerpt", {}).get("rendered", ""))
        plain_body = strip_tags(body_html)
        if not excerpt_txt:
            excerpt_txt = plain_body[:220] + ("…" if len(plain_body) > 220 else "")

        fm_id = p.get("featured_media")
        fm_url = ""
        if fm_id and str(fm_id) in media_map:
            fm_url = rewrite_asset_url(media_map[str(fm_id)], asset_map)
        elif fm_id and fm_id in media_map:
            fm_url = rewrite_asset_url(media_map[fm_id], asset_map)

        featured_block = ""
        if fm_url and fm_url not in body_html and p["id"] != 6377:
            featured_block = f'<figure class="article-featured"><img src="{fm_url}" alt="{html_mod.escape(title_txt)}"></figure>'

        if idx + 1 < len(posts_sorted):
            older = posts_sorted[idx + 1]
            prev_html = (
                f'<a href="{link_to_path(older["link"])}">'
                f'<span class="pn-lbl">← Older dispatch</span>'
                f'<span class="pn-title">{html_mod.escape(strip_tags(older["title"]["rendered"]))}</span></a>'
            )
        else:
            prev_html = "<div></div>"
        if idx - 1 >= 0:
            newer = posts_sorted[idx - 1]
            next_html = (
                f'<a class="pn-next" href="{link_to_path(newer["link"])}">'
                f'<span class="pn-lbl">Newer dispatch →</span>'
                f'<span class="pn-title">{html_mod.escape(strip_tags(newer["title"]["rendered"]))}</span></a>'
            )
        else:
            next_html = "<div></div>"

        inner = f"""<div class="a4h">
{sub_header}
<section class="sub-hero">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><a href="/#archive">Archive</a><span>/</span><span>{date_str}</span></nav>
    <h1>{html_mod.escape(title_txt)}</h1>
    <div class="sub-meta"><span>Published {date_str}</span><span>·</span><span>KGAIN Archive · ai4hiretext.com</span></div>
    {f'<div class="cat-pills">{pills_html}</div>' if pills_html else ''}
  </div>
</section>
<div class="wrap layout">
  <main class="main">
    <article class="article-card">
      {featured_block}
      <div class="article-body">
        {body_html}
      </div>
    </article>
    <nav class="post-nav" aria-label="Dispatch navigation">
      {prev_html}
      {next_html}
    </nav>
  </main>
  {sidebar}
</div>
{footer}
</div>"""

        out_dir = SITE / path.strip("/")
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "index.html").write_text(
            page_shell(f"{title_txt} | ai4hiretext.com", excerpt_txt, inner)
        )
        posts_written += 1

        search_records.append({
            "t": title_txt,
            "u": path,
            "d": date_str,
            "iso": date_iso,
            "c": cat_names,
            "e": excerpt_txt[:260],
            "b": plain_body[:450],
            "k": "post"
        })

    # 5. Write all Published Pages
    pages_written = 0
    for pg in pages:
        path = link_to_path(pg["link"])
        title_txt = strip_tags(pg["title"]["rendered"])
        body_html = clean_html_content(pg["content"]["rendered"], asset_map)
        plain_body = strip_tags(body_html)
        excerpt_txt = plain_body[:220] + ("…" if len(plain_body) > 220 else "")

        inner = f"""<div class="a4h">
{sub_header}
<section class="sub-hero">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><span>{html_mod.escape(title_txt)}</span></nav>
    <h1>{html_mod.escape(title_txt)}</h1>
    <div class="sub-meta"><span>ai4hiretext.com</span><span>·</span><span>AI Archive &amp; Persona Lab for Heavy Iron Media</span></div>
  </div>
</section>
<div class="wrap layout">
  <main class="main">
    <article class="article-card">
      <div class="article-body">
        {body_html}
      </div>
    </article>
  </main>
  {sidebar}
</div>
{footer}
</div>"""
        out_dir = SITE / path.strip("/")
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "index.html").write_text(
            page_shell(f"{title_txt} | ai4hiretext.com", excerpt_txt, inner)
        )
        pages_written += 1

        search_records.append({
            "t": title_txt,
            "u": path,
            "d": fmt_date(pg.get("date", "")),
            "iso": pg.get("date", "")[:10],
            "c": ["Page"],
            "e": excerpt_txt[:260],
            "b": plain_body[:450],
            "k": "page"
        })

    # 6. Write all 26 Category Archive pages
    cats_written = 0
    for c in cats:
        path = link_to_path(c["link"])
        cname = html_mod.unescape(c["name"])
        cdesc = strip_tags(c.get("description", ""))
        c_posts = [p for p in posts_sorted if c["id"] in p.get("categories", [])]

        cards = []
        for p in c_posts:
            purl = link_to_path(p["link"])
            ptitle = strip_tags(p["title"]["rendered"])
            pdate = fmt_date(p.get("date", ""))
            pex = strip_tags(p.get("excerpt", {}).get("rendered", "")) or strip_tags(p["content"]["rendered"])[:200]
            fm_id = p.get("featured_media")
            fm_url = ""
            if fm_id and p["id"] != 6377:
                raw_fm = media_map.get(str(fm_id)) or media_map.get(fm_id) or ""
                fm_url = rewrite_asset_url(raw_fm, asset_map)
            if fm_url:
                cards.append(
                    f'<article class="archive-item">'
                    f'<a class="archive-thumb" href="{purl}"><img src="{fm_url}" alt="{html_mod.escape(ptitle)}" loading="lazy"></a>'
                    f'<div class="archive-info">'
                    f'<div class="archive-meta"><span>{pdate}</span><span class="cat">{html_mod.escape(cname)}</span></div>'
                    f'<h2><a href="{purl}">{html_mod.escape(ptitle)}</a></h2>'
                    f'<p>{html_mod.escape(pex[:220])}</p>'
                    f'<a class="read" href="{purl}">Read dispatch →</a>'
                    f'</div></article>'
                )
            else:
                cards.append(
                    f'<article class="archive-item no-thumb">'
                    f'<div class="archive-info">'
                    f'<div class="archive-meta"><span>{pdate}</span><span class="cat">{html_mod.escape(cname)}</span></div>'
                    f'<h2><a href="{purl}">{html_mod.escape(ptitle)}</a></h2>'
                    f'<p>{html_mod.escape(pex[:220])}</p>'
                    f'<a class="read" href="{purl}">Read dispatch →</a>'
                    f'</div></article>'
                )

        inner = f"""<div class="a4h">
{sub_header}
<section class="sub-hero">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><a href="/#categories">Categories</a><span>/</span><span>{html_mod.escape(cname)}</span></nav>
    <h1>{html_mod.escape(cname)}</h1>
    <div class="sub-meta"><span>{len(c_posts)} published {"dispatch" if len(c_posts)==1 else "dispatches"}</span><span>·</span><span>KGAIN Category Archive</span></div>
    {f'<p class="lead" style="margin-top:12px;color:#CFCBC3;max-width:720px;">{html_mod.escape(cdesc)}</p>' if cdesc else ''}
  </div>
</section>
<div class="wrap layout">
  <main class="main">
    <div class="archive-list">
      {"".join(cards) if cards else '<div class="article-card"><p>No published dispatches in this category yet.</p></div>'}
    </div>
  </main>
  {sidebar}
</div>
{footer}
</div>"""
        out_dir = SITE / path.strip("/")
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "index.html").write_text(
            page_shell(f"{cname} — Archive | ai4hiretext.com", f"{len(c_posts)} dispatches in {cname} on ai4hiretext.com.", inner)
        )
        cats_written += 1

    # 7. Write /search-index.json and /search/index.html
    (SITE / "search-index.json").write_text(json.dumps(search_records, separators=(",", ":")))

    search_js = """<script>
(function(){
  var input = document.getElementById('a4h-page-search');
  var statusEl = document.getElementById('a4h-search-status');
  var listEl = document.getElementById('a4h-search-results');
  var data = null;

  function esc(s){ return (s||'').replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
  function hi(text, terms){
    var out = esc(text);
    terms.forEach(function(t){
      if (t.length < 2) return;
      var escaped = t.replace(/[.*+?^$|()\\[\\]\\\\]/g, '\\\\$&');
      var re = new RegExp('(' + escaped + ')', 'ig');
      out = out.replace(re, '<mark>$1</mark>');
    });
    return out;
  }

  function run(q){
    q = (q || '').trim();
    if (!data) return;
    if (!q) {
      statusEl.innerHTML = 'Showing latest <strong>20</strong> of <strong>' + data.length + '</strong> archived items. Type above to search.';
      render(data.slice(0, 20), []);
      return;
    }
    var terms = q.toLowerCase().split(/\\s+/).filter(Boolean);
    var scored = [];
    for (var i = 0; i < data.length; i++) {
      var item = data[i];
      var tl = item.t.toLowerCase();
      var cl = item.c.join(' ').toLowerCase();
      var el = item.e.toLowerCase();
      var bl = item.b.toLowerCase();
      var score = 0;
      var matchedAll = true;
      for (var j = 0; j < terms.length; j++) {
        var term = terms[j];
        var s = 0;
        if (tl.indexOf(term) !== -1) s += 10;
        if (cl.indexOf(term) !== -1) s += 6;
        if (el.indexOf(term) !== -1) s += 3;
        if (bl.indexOf(term) !== -1) s += 1;
        if (s === 0) matchedAll = false;
        score += s;
      }
      if (score > 0) {
        if (matchedAll) score += 12;
        if (tl.indexOf(q.toLowerCase()) !== -1) score += 15;
        scored.push({ item: item, score: score });
      }
    }
    scored.sort(function(a, b){ return b.score - a.score || (b.item.iso > a.item.iso ? 1 : -1); });
    statusEl.innerHTML = 'Found <strong>' + scored.length + '</strong> ' + (scored.length === 1 ? 'match' : 'matches') + ' for &ldquo;' + esc(q) + '&rdquo;';
    render(scored.map(function(x){ return x.item; }), terms);
  }

  function render(items, terms){
    if (!items.length) {
      listEl.innerHTML = '<div class="article-card"><p>No dispatches matched that query. Try a persona name (Ursa, Fleek, Evie, Bubba, Winchester, Kalahari) or a topic like heavy industry, crypto, or Grok.</p></div>';
      return;
    }
    listEl.innerHTML = items.map(function(it){
      var cats = it.c.slice(0, 3).map(esc).join(' · ');
      return '<article class="archive-item no-thumb"><div class="archive-info">'
        + '<div class="archive-meta"><span>' + esc(it.d) + '</span>' + (cats ? '<span class="cat">' + cats + '</span>' : '') + '</div>'
        + '<h2><a href="' + esc(it.u) + '">' + hi(it.t, terms) + '</a></h2>'
        + '<p>' + hi(it.e, terms) + '</p>'
        + '<a class="read" href="' + esc(it.u) + '">Read dispatch →</a>'
        + '</div></article>';
    }).join('');
  }

  var params = new URLSearchParams(window.location.search);
  var initial = params.get('s') || '';
  if (input) input.value = initial;

  fetch('/search-index.json')
    .then(function(r){ return r.json(); })
    .then(function(d){ data = d; run(initial); })
    .catch(function(){ statusEl.textContent = 'Could not load search index.'; });

  if (input) {
    input.addEventListener('input', function(){
      var val = input.value;
      var u = new URL(window.location.href);
      if (val.trim()) u.searchParams.set('s', val.trim()); else u.searchParams.delete('s');
      window.history.replaceState(null, '', u.toString());
      run(val);
    });
  }
})();
</script>"""

    search_inner = f"""<div class="a4h">
{sub_header}
<section class="sub-hero">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><span>Search Archive</span></nav>
    <h1>Search the KGAIN Archive</h1>
    <div style="max-width:680px;margin-top:18px;">
      <form class="search" role="search" action="/search/" method="get">
        <label for="a4h-page-search" aria-label="Search the archive">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"></circle><path d="M20 20l-3.8-3.8"></path></svg>
        </label>
        <input id="a4h-page-search" type="search" name="s" placeholder="Search personas, dispatches, topics…" autocomplete="off" autofocus>
        <button type="submit">Search</button>
      </form>
    </div>
  </div>
</section>
<div class="wrap layout">
  <main class="main">
    <div id="a4h-search-status" class="search-status">Loading archive index…</div>
    <div id="a4h-search-results" class="archive-list"></div>
  </main>
  {sidebar}
</div>
{footer}
</div>"""
    (SITE / "search").mkdir(parents=True, exist_ok=True)
    (SITE / "search" / "index.html").write_text(
        page_shell("Search Archive | ai4hiretext.com", "Search all 198 published dispatches in the KGAIN AI Archive.", search_inner, extra_script=search_js)
    )

    # 8. Write /404.html
    nf_inner = f"""<div class="a4h">
{sub_header}
<div class="wrap">
  <div class="notfound">
    <div class="code">404 · Dispatch Not Found</div>
    <h1>Off the grid.</h1>
    <p>That URL isn’t in the KGAIN archive. Search all 198 published dispatches below or head back to the index.</p>
    <form class="search" role="search" action="/search/" method="get">
      <label for="a4h-404-search" aria-label="Search the archive">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"></circle><path d="M20 20l-3.8-3.8"></path></svg>
      </label>
      <input id="a4h-404-search" type="search" name="s" placeholder="Search the KGAIN archive…" autocomplete="off">
      <button type="submit">Search</button>
    </form>
    <div class="nf-links">
      <a class="btn btn-amber" href="/">Back to ai4hiretext.com</a>
      <a class="btn btn-ghost" href="https://heavyironmedia.com/">Heavy Iron Media ↗</a>
    </div>
  </div>
</div>
{footer}
</div>"""
    (SITE / "404.html").write_text(
        page_shell("404 — Not Found | ai4hiretext.com", "Page not found in the KGAIN AI Archive.", nf_inner)
    )

    all_files = [f for f in SITE.rglob("*") if f.is_file()]
    total_mb = sum(f.stat().st_size for f in all_files) / (1024 * 1024)
    print(f"BUILD COMPLETE:")
    print(f"  Posts written:      {posts_written}")
    print(f"  Pages written:      {pages_written}")
    print(f"  Categories written: {cats_written}")
    print(f"  Search index items: {len(search_records)} ({(SITE/'search-index.json').stat().st_size/1024:.1f} KB)")
    print(f"  Total files in site/: {len(all_files)} ({total_mb:.1f} MB)")

if __name__ == "__main__":
    build()
