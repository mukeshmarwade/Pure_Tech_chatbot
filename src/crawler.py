"""Crawl same-domain pages, strip boilerplate, deduplicate content."""
import hashlib
import json
import os
import re
from collections import deque
from urllib.parse import urljoin, urlparse, urldefrag

import requests
from bs4 import BeautifulSoup

from config import BASE_URL, MAX_PAGES, DATA_FILE

SKIP_EXT = (".pdf", ".jpg", ".jpeg", ".png", ".svg", ".gif", ".zip", ".webp", ".mp4")
SKIP_PATH = ("/privacy", "/terms", "/cookie", "/login", "/wp-admin", "/tag/", "/author/")
JUNK_TAGS = ["script", "style", "noscript", "svg", "nav", "header", "footer",
             "aside", "form", "iframe", "button"]
JUNK_ATTR = re.compile(r"(menu|nav|footer|header|cookie|popup|breadcrumb|sidebar|social)", re.I)


def _clean(html: str) -> tuple[str, str]:
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text(strip=True) if soup.title else ""
    for t in soup(JUNK_TAGS):
        t.decompose()
    for t in soup.find_all(attrs={"class": JUNK_ATTR}):
        t.decompose()
    for t in soup.find_all(attrs={"id": JUNK_ATTR}):
        t.decompose()
    return title, soup.get_text("\n", strip=True)


def _valid(url: str) -> bool:
    p = urlparse(url)
    return (p.netloc.replace("www.", "") == urlparse(BASE_URL).netloc.replace("www.", "")
            and not p.path.lower().endswith(SKIP_EXT)
            and not any(s in p.path.lower() for s in SKIP_PATH))


def crawl() -> list[dict]:
    seen_urls, seen_lines, seen_pages = set(), set(), set()
    queue, pages = deque([BASE_URL]), []
    headers = {"User-Agent": "Mozilla/5.0 (PureTechBot prototype)"}

    while queue and len(pages) < MAX_PAGES:
        url = urldefrag(queue.popleft())[0].rstrip("/")
        if url in seen_urls:
            continue
        seen_urls.add(url)
        try:
            r = requests.get(url, headers=headers, timeout=15)
            if r.status_code != 200 or "text/html" not in r.headers.get("content-type", ""):
                continue
        except requests.RequestException:
            continue

        # collect links from the raw page (before cleaning removes nav)
        for a in BeautifulSoup(r.text, "html.parser").find_all("a", href=True):
            link = urldefrag(urljoin(url, a["href"]))[0].rstrip("/")
            if _valid(link) and link not in seen_urls:
                queue.append(link)

        title, text = _clean(r.text)
        lines = []
        for ln in text.splitlines():
            ln = ln.strip()
            h = hashlib.md5(ln.lower().encode()).hexdigest()
            if len(ln) < 3 or h in seen_lines:
                continue
            seen_lines.add(h)
            lines.append(ln)
        body = "\n".join(lines)

        ph = hashlib.md5(body.encode()).hexdigest()
        if len(body) < 150 or ph in seen_pages:
            continue
        seen_pages.add(ph)
        pages.append({"url": url, "title": title, "text": body})
        print(f"[ok] {url} ({len(body)} chars)")

    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(pages, f, ensure_ascii=False, indent=2)
    return pages
