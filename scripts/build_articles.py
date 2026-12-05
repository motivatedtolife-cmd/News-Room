#!/usr/bin/env python3
"""Generate crawlable article pages and standard/Google News sitemaps."""
import hashlib, html, json, re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data/stories.json"
BASE="https://neuralbrief.onrender.com"
IST=ZoneInfo("Asia/Kolkata")
def esc(v): return html.escape(str(v or ""),quote=True)
def slugify(v): return re.sub(r"[^a-z0-9]+","-",str(v).lower()).strip("-")[:70].strip("-") or "story"
def slug_for(s):
 title=(s.get("editorial") or {}).get("headline") or s.get("title") or "story"
 return slugify(title)+"-"+hashlib.sha256((s.get("url") or title).encode()).hexdigest()[:8]
def utc(v):
 d=datetime.fromisoformat(v.replace("Z","+00:00"))
 if d.tzinfo is None: d=d.replace(tzinfo=timezone.utc)
 return d.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")
def art_svg(seed, category):
    palettes = {
        "Research": ("#112b45", "#56d6cf", "#c8f36a"),
        "Industry": ("#17253d", "#68b8ff", "#b8e7dc"),
        "Products": ("#182b42", "#9b9cff", "#6ce2dc"),
    }
    bg, accent, glow = palettes.get(category, ("#13283e", "#63cfc8", "#c8f36a"))
    a = 90 + seed % 180
    b = 110 + (seed // 7) % 150
    c = 80 + (seed // 13) % 190
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 675" role="img" aria-label="Abstract technology illustration">
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{bg}"/><stop offset="1" stop-color="#081522"/></linearGradient><radialGradient id="glow"><stop stop-color="{glow}" stop-opacity=".8"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient><linearGradient id="orb" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#f1ffd0"/><stop offset=".35" stop-color="{accent}"/><stop offset="1" stop-color="#214b68"/></linearGradient></defs>
<rect width="1200" height="675" fill="url(#bg)"/><circle cx="{a+620}" cy="{b+120}" r="330" fill="url(#glow)" opacity=".6"/>
<g fill="none" stroke="{accent}" stroke-opacity=".28"><path d="M0 120H1200M0 240H1200M0 360H1200M0 480H1200M0 600H1200"/><path d="M100 0V675M250 0V675M400 0V675M550 0V675M700 0V675M850 0V675M1000 0V675M1150 0V675"/></g>
<g fill="none" stroke="{glow}" stroke-width="2" opacity=".8"><circle cx="{a+600}" cy="{b+80}" r="{c}"/><circle cx="{a+600}" cy="{b+80}" r="{c+65}"/><ellipse cx="{a+600}" cy="{b+80}" rx="{c+130}" ry="{max(60,c//2)}" transform="rotate(-28 {a+600} {b+80})"/><path d="M{a+250} {b+250}L{a+600} {b+80}L{a+900} {b+290}L{a+600} {b+420}Z"/></g>
<circle cx="{a+600}" cy="{b+80}" r="105" fill="url(#orb)"/><circle cx="{a+600}" cy="{b+80}" r="122" fill="none" stroke="#eaffdc" stroke-opacity=".6" stroke-width="2"/>
<g fill="{glow}"><circle cx="{a+250}" cy="{b+250}" r="9"/><circle cx="{a+900}" cy="{b+290}" r="8"/><circle cx="{a+600}" cy="{b+420}" r="7"/></g>
<text x="58" y="610" fill="#e5f3f3" font-family="Arial,sans-serif" font-size="22" letter-spacing="8" opacity=".75">NEURALBRIEF  /  THE SIGNAL</text></svg>'''

def render(s):
 e=s.get("editorial") or {}; title=e.get("headline") or s.get("title") or "NeuralBrief story"
 desc=e.get("dek") or e.get("what_happened") or s.get("rss_summary") or title
 pub=utc(s.get("edition_published_at") or s["date"]); slug=s["slug"]; sections=[]
 for h,k in [("What happened?","what_happened"),("Why it matters","why_it_matters"),("What to watch","what_next"),("NeuralBrief takeaway","takeaway")]:
  if e.get(k): sections.append(f'<section><h2>{esc(h)}</h2><p>{esc(e[k])}</p></section>')
 if e.get("key_details"): sections.insert(1,'<section><h2>Key details</h2><ul>'+''.join(f'<li>{esc(x)}</li>' for x in e["key_details"])+'</ul></section>')
 category_slug=slugify(s.get("category","industry"))
 art=f"/assets/story-art/{slug}.svg"
 schema={"@context":"https://schema.org","@type":"NewsArticle","mainEntityOfPage":{"@type":"WebPage","@id":f"{BASE}/articles/{slug}/"},"headline":title,"description":desc,"datePublished":pub,"dateModified":pub,"author":{"@type":"Organization","name":"NeuralBrief Editorial Desk"},"publisher":{"@type":"Organization","name":"NeuralBrief"},"articleSection":s.get("category","Technology"),"inLanguage":"en","isAccessibleForFree":True}
 ld=json.dumps(schema,ensure_ascii=False).replace("<","\\u003c")
 label=datetime.fromisoformat(s["date"].replace("Z","+00:00")).astimezone(IST).strftime("%d %b %Y")
 edition_label=datetime.fromisoformat(s.get("edition_published_at",s["date"]).replace("Z","+00:00")).astimezone(IST).strftime("%d %b %Y")
 return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} | NeuralBrief</title><meta name="description" content="{esc(desc[:300])}"><link rel="canonical" href="{BASE}/articles/{slug}/"><meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article"><meta property="og:site_name" content="NeuralBrief"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc[:300])}"><meta property="og:url" content="{BASE}/articles/{slug}/"><meta property="og:image" content="{BASE}{art}"><meta property="article:published_time" content="{pub}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{BASE}{art}"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc[:200])}"><script type="application/ld+json">{ld}</script>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet"><link rel="stylesheet" href="/styles.css">
<style>.article-shell{{max-width:850px;margin:0 auto;padding:64px 6% 90px}}.article-back{{display:inline-block;color:#267f7a;text-decoration:none;font-weight:700;font-size:12px;margin-bottom:35px}}.article-category{{font-size:10px;letter-spacing:.14em;text-transform:uppercase;color:#47817e;font-weight:800}}.article-shell h1{{font:800 clamp(34px,6vw,58px)/1.08 Manrope,sans-serif;letter-spacing:-.06em;color:#101b2b;margin:18px 0}}.article-dek{{font-size:18px;line-height:1.65;color:#617086;max-width:740px}}.article-byline{{margin:25px 0 35px;padding-bottom:22px;border-bottom:1px solid #dfe7ed;color:#8190a0;font-size:11px}}.article-content{{background:#fff;border-radius:16px;padding:clamp(22px,5vw,46px);box-shadow:0 10px 35px #1a2a3d0b}}.article-content section{{margin:0 0 28px}}.article-content h2{{font:800 18px Manrope,sans-serif;color:#15283b;margin:0 0 10px}}.article-content p,.article-content li{{font:400 15px/1.85 'DM Sans',sans-serif;color:#526477}}.article-content ul{{padding-left:22px}}.article-content li{{padding:4px 0}}.source-link{{display:inline-block;margin-top:10px;color:#267f7a;font-size:12px;font-weight:700;text-decoration:none}}.article-disclosure{{font-size:11px;color:#8592a1;margin-top:26px;line-height:1.7}}@media(max-width:760px){{.article-shell{{padding:42px 5% 60px}}.article-dek{{font-size:15px}}.article-content p,.article-content li{{font-size:14px}}}}</style></head><body>
<header class="masthead"><a class="wordmark" href="/" aria-label="NeuralBrief home">Neural<span>Brief</span><i>.</i></a><nav aria-label="Main navigation"><a href="/">Latest</a><a href="/#about">About</a></nav><div class="edition">AI & TECHNOLOGY</div></header>
<main class="article-shell"><a class="article-back" href="/">← BACK TO NEURALBRIEF</a><div class="article-category">{esc(s.get("category","AI & TECHNOLOGY"))}</div><h1>{esc(title)}</h1><p class="article-dek">{esc(desc)}</p><div class="article-byline">NEURALBRIEF EDITION · <time datetime="{pub}">{edition_label}</time> <span class="source-date">· SOURCE PUBLISHED {label}</span></div><img class="article-hero-image" src="{art}" alt="Abstract editorial illustration for {esc(title)}" fetchpriority="high"><article class="article-content">{''.join(sections)}<p><a class="source-link" href="{esc(s.get("url",""))}" target="_blank" rel="noopener noreferrer">Source: ↗</a></p></article><p class="article-disclosure">This is an independently written summary based on the linked source. Consult the original publisher for full context, updates and corrections.</p></main>
<footer><a class="wordmark" href="/">Neural<span>Brief</span><i>.</i></a><p>Independent perspective on artificial intelligence.</p><div><a href="/privacy.html">Privacy</a><a href="/disclaimer.html">Disclaimer</a><a href="mailto:neuralbrief01@gmail.com">Contact</a></div><small>© {datetime.now(IST).year} NeuralBrief. Sources retain ownership of their reporting.</small></footer></body></html>'''
def main():
 data=json.loads(DATA.read_text(encoding="utf-8"))
 stories=[s for s in data.get("stories",[]) if s.get("editorial_status")=="published" and s.get("editorial") and s.get("date") and s.get("url")]
 for s in stories:
  s.setdefault("edition_published_at", data.get("generated_at") or datetime.now(timezone.utc).isoformat())
  s["slug"]=slug_for(s)
  seed=int(hashlib.sha256((s.get("url") or s["slug"]).encode()).hexdigest()[:8],16)
  art_dir=ROOT/"assets"/"story-art"; art_dir.mkdir(parents=True,exist_ok=True)
  art_file=art_dir/(s["slug"]+".svg")
  if not art_file.exists(): art_file.write_text(art_svg(seed,s.get("category","")),encoding="utf-8")
  target=ROOT/"articles"/s["slug"]/"index.html"; target.parent.mkdir(parents=True,exist_ok=True); target.write_text(render(s),encoding="utf-8")
 DATA.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 urls=[f"{BASE}/",f"{BASE}/privacy.html",f"{BASE}/disclaimer.html"]+[f"{BASE}/articles/{s['slug']}/" for s in stories]
 xml='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f"  <url><loc>{u}</loc></url>\n" for u in urls)+'</urlset>\n'
 (ROOT/"sitemap.xml").write_text(xml,encoding="utf-8")
 now=datetime.now(timezone.utc); recent=[]
 for s in stories:
  d=datetime.fromisoformat((s.get("edition_published_at") or s["date"]).replace("Z","+00:00"))
  if timedelta(0)<=now-d<=timedelta(days=2): recent.append(s)
 news='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">\n'
 for s in recent:
  title=esc((s.get("editorial") or {}).get("headline") or s.get("title"))
  news+=f"  <url><loc>{BASE}/articles/{s['slug']}/</loc><news:news><news:publication><news:name>NeuralBrief</news:name><news:language>en</news:language></news:publication><news:publication_date>{utc(s.get('edition_published_at') or s['date'])}</news:publication_date><news:title>{title}</news:title></news:news></url>\n"
 news+='</urlset>\n'; (ROOT/"news-sitemap.xml").write_text(news,encoding="utf-8")
 print(f"Generated {len(stories)} article pages; {len(recent)} news sitemap entries.")
if __name__=="__main__": main()

# Rebuild article pages and sitemaps after the December 5 evening edition.
