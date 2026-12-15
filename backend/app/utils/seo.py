from bs4 import BeautifulSoup
import json
def analyze_html(html: str, url: str, status_code: int):
    soup=BeautifulSoup(html,"lxml")
    title=soup.title.string.strip() if soup.title and soup.title.string else ""
    meta=soup.find("meta", attrs={"name":"description"})
    desc=(meta.get("content","") or "") if meta else ""
    h1=[t.get_text(strip=True) for t in soup.find_all("h1")]
    h2=[t.get_text(strip=True) for t in soup.find_all("h2")]
    imgs=soup.find_all("img"); missing_alt=sum(1 for i in imgs if not (i.get("alt") or "").strip())
    canon=soup.find("link", rel="canonical"); canonical=canon.get("href") if canon else None
    robots_meta=soup.find("meta", attrs={"name":"robots"})
    robots=(robots_meta.get("content","") if robots_meta else "")
    ld=[json.loads(s.string) for s in soup.find_all("script", type="application/ld+json") if s.string and s.string.strip().startswith("{")]
    from urllib.parse import urlparse
    host=urlparse(url).netloc
    internal=external=0
    for a in soup.find_all("a", href=True):
        href=a["href"]
        if href.startswith("#") or href.startswith("mailto:") or href.startswith("tel:"): continue
        if href.startswith("/") or urlparse(href).netloc==host: internal+=1
        elif href.startswith("http"): external+=1
    recs=[]
    if not title: recs.append("Add a descriptive page title.")
    elif len(title)>60: recs.append(f"Title is {len(title)} chars — aim for 50-60.")
    if not desc: recs.append("Add a meta description (140-160 chars).")
    elif not (120 <= len(desc) <= 160): recs.append(f"Meta description is {len(desc)} chars — aim for 140-160.")
    if not h1: recs.append("Add exactly one H1 heading.")
    if len(h1)>1: recs.append("Multiple H1 tags found — use one H1 per page.")
    if missing_alt: recs.append(f"{missing_alt} image(s) missing ALT text.")
    if not canonical: recs.append("Add a canonical URL.")
    if not url.startswith("https://"): recs.append("Use HTTPS.")
    return {"url":url,"status_code":status_code,"https":url.startswith("https://"),"title":title,"title_length":len(title),
    "meta_description":desc,"meta_description_length":len(desc),"h1":h1,"h2":h2,"h1_count":len(h1),"h2_count":len(h2),
    "images_total":len(imgs),"images_missing_alt":missing_alt,"canonical":canonical,"robots_meta":robots,
    "structured_data_types":[d.get("@type") for d in ld if isinstance(d,dict)],"structured_data_count":len(ld),
    "internal_links":internal,"external_links":external,"recommendations":recs}
