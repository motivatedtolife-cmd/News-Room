#!/usr/bin/env python3
"""Collect public RSS headlines and short feed excerpts; never republishes full articles."""
import json, re, hashlib, html, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

FEEDS = [
 ("OpenAI","https://openai.com/news/rss.xml","Products"),
 ("Google DeepMind","https://deepmind.google/blog/rss.xml","Research"),
 ("Anthropic","https://www.anthropic.com/news/rss.xml","Industry"),
 ("Microsoft AI","https://blogs.microsoft.com/ai/feed/","Industry"),
 ("NVIDIA","https://blogs.nvidia.com/blog/category/deep-learning/feed/","Research"),
 ("MIT Technology Review","https://www.technologyreview.com/topic/artificial-intelligence/feed/","Research"),
]
OUT = Path("data/stories.json")
HEADERS = {"User-Agent":"NeuralBriefBot/1.0 (+https://neuralbrief.onrender.com; editorial RSS reader)"}

def clean(value):
    value = re.sub(r"<(script|style)[^>]*>.*?</\\1>", " ", value or "", flags=re.I|re.S)
    value = re.sub(r"<[^>]+>", " ", value)
    value = html.unescape(value)
    return re.sub(r"\\s+", " ", value).strip()

def local(tag):
    return tag.rsplit("}",1)[-1].lower()

def parse_feed(name, url, category):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as response:
        root = ET.fromstring(response.read())
    found=[]
    for node in root.iter():
        if local(node.tag) not in ("item","entry"): continue
        fields={}
        for child in list(node):
            key=local(child.tag)
            if key=="link":
                fields[key]=child.attrib.get("href") or (child.text or "").strip()
            elif key in ("title","description","summary","encoded","published","pubdate","updated","date","content"):
                fields[key]=" ".join(child.itertext()).strip()
        title=clean(fields.get("title",""))
        link=fields.get("link","").strip()
        if not title or not link.startswith(("https://","http://")): continue
        summary=clean(fields.get("summary") or fields.get("description") or fields.get("encoded") or fields.get("content") or "")
        summary=summary[:320].rsplit(" ",1)[0] if len(summary)>320 else summary
        date=fields.get("published") or fields.get("pubdate") or fields.get("updated") or fields.get("date") or ""
        found.append({"title":title,"url":link,"summary":summary,"source":name,"category":category,"date":date})
    return found

def main():
    stories=[]; errors=[]
    for name,url,category in FEEDS:
        try: stories.extend(parse_feed(name,url,category))
        except Exception as exc: errors.append(f"{name}: {type(exc).__name__}")
    unique={}
    for item in stories:
        key=hashlib.sha256((item["title"].lower()+"|"+item["url"].split("?")[0]).encode()).hexdigest()
        if key not in unique: unique[key]=item
    result=list(unique.values())
    result.sort(key=lambda x:x.get("date",""), reverse=True)
    result=result[:30]
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps({"generated_at":datetime.now(timezone.utc).isoformat(),"stories":result,"feed_errors":errors},ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"Published dataset: {len(result)} stories; feed errors: {len(errors)}")
if __name__=="__main__": main()
