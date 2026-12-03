"""Citirea joburilor de pe pagina oficiala Hendrickson (Europa / Romania).

Pagina este un tabel HTML cu coloanele Location / Position / Description;
randurile comentate nu sunt anunturi active. Daca pagina nu poate fi citita
sau formatul se schimba, `find_jobs()` intoarce `None`, iar apelantul nu
sterge joburile existente ale acestei surse.
"""

import html
import re
import urllib.error
import urllib.request

from .anaf import clean_title
from .config import scraper_config

PAGE = scraper_config["websiteUrl"]
USER_AGENT = scraper_config["userAgent"]
ROW_RE = re.compile(r"<tr\b[^>]*>(.*?)</tr>", re.S | re.I)
CELL_RE = re.compile(r"<t[dh]\b[^>]*>(.*?)</t[dh]>", re.S | re.I)
LINK_RE = re.compile(r"<a\b[^>]*href=[\"']([^\"']+)[\"']", re.I)


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return response.read().decode("utf-8", "replace")
    except (urllib.error.HTTPError, urllib.error.URLError, OSError, ValueError) as exc:
        print(f"AVERTISMENT: pagina Hendrickson indisponibila ({url}): {exc}")
        return None


def clean(fragment):
    return html.unescape(" ".join(re.sub(r"<[^>]+>", " ", fragment).split())).strip()


def find_jobs():
    """Joburile din tabel sau None daca pagina nu poate fi citita."""
    page = fetch(PAGE)
    if page is None:
        return None
    page = re.sub(r"<!--.*?-->", "", page, flags=re.S)
    jobs, seen = [], set()
    for row in ROW_RE.findall(page):
        cells = [clean(cell) for cell in CELL_RE.findall(row)]
        if len(cells) < 2 or "romania" not in cells[0].lower():
            continue
        title = clean_title(cells[1])
        if not title or title.lower() in ("position", "location"):
            continue
        links = LINK_RE.findall(row)
        url = PAGE
        if links:
            url = links[0]
            if url.startswith("/"):
                url = "https://www.hendrickson-intl.com" + url
        if url in seen:
            continue
        seen.add(url)
        location = re.sub(r",\s*Romania$", "", cells[0], flags=re.I).strip()
        jobs.append({
            "title": title,
            "url": url,
            "location": [location] if location else [],
            "date": None,
        })
    return jobs
