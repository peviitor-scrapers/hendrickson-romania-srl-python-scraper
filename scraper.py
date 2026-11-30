#!/usr/bin/env python3
"""Scraper pentru HENDRICKSON ROMANIA SRL (CIF 10405877) - peviitor.ro.

Surse publice, fără autentificare:
  1. ANOFM (API public, după CIF) - 2 anunțuri proaspete la 30.11.2026;
     runnerul central `peviitor-ro/anofm_scraper` are scraperFile setat, dar
     `/v1/scraper/jobs/?cif=10405877` dă 404, deci joburile nu sunt livrate.
  2. Pagina oficială de cariere Europa/România:
     https://www.hendrickson-intl.com/en-eu/work-for-us/europe-job-pages/work-for-us-romania
     Joburile sunt într-un tabel HTML cu coloanele Location / Position /
     Description; rândurile comentate în HTML nu sunt anunțuri active.

GDPR: nu citim contactele personale din ANOFM, doar datele jobului.
"""

import argparse
import html
import json
import re
import urllib.request
from datetime import datetime, timedelta, timezone

CIF = "10405877"
COMPANY = "HENDRICKSON ROMANIA SRL"
PAGE = ("https://www.hendrickson-intl.com/en-eu/work-for-us/europe-job-pages/"
        "work-for-us-romania")
ANOFM_API = "https://mediere.anofm.ro/api/entity/vw_public_job_posting"
ANOFM_LINK = "https://mediere.anofm.ro/app/module/mediere/job/{}"
MAX_AGE_DAYS = 180
UPLOAD_URL = "https://api.peviitor.ro/v1/scraper/jobs/upload/"
USER_AGENT = "hendrickson-romania-srl-python-scraper"
ROW_RE = re.compile(r"<tr\b[^>]*>(.*?)</tr>", re.S | re.I)
CELL_RE = re.compile(r"<t[dh]\b[^>]*>(.*?)</t[dh]>", re.S | re.I)
LINK_RE = re.compile(r"<a\b[^>]*href=[\"']([^\"']+)[\"']", re.I)


def fetch(url, data=None):
    headers = {"User-Agent": USER_AGENT}
    if data is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(data).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode("utf-8", "replace")


def clean(fragment):
    return html.unescape(" ".join(re.sub(r"<[^>]+>", " ", fragment).split())).strip()


def find_website_jobs():
    page = re.sub(r"<!--.*?-->", "", fetch(PAGE), flags=re.S)
    jobs = []
    for row in ROW_RE.findall(page):
        cells = [clean(c) for c in CELL_RE.findall(row)]
        if len(cells) < 2 or "romania" not in cells[0].lower():
            continue
        title = cells[1]
        if not title or title.lower() in ("position", "location"):
            continue
        links = LINK_RE.findall(row)
        url = PAGE
        if links:
            url = links[0]
            if url.startswith("/"):
                url = "https://www.hendrickson-intl.com" + url
        jobs.append({"title": title, "url": url, "location": [cells[0]],
                     "date": None, "source": PAGE})
    return jobs


def find_anofm_jobs():
    jobs, page = [], 1
    cutoff = datetime.now() - timedelta(days=MAX_AGE_DAYS)
    while True:
        payload = {"current": page, "rowCount": 100,
                   "sort": {"created_at": "desc"},
                   "employer_tax_code": CIF}
        data = json.loads(fetch(ANOFM_API, payload))
        rows = data.get("rows") or []
        for row in rows:
            raw = str(row.get("created_at") or "")
            created = None
            if raw:
                try:
                    dt = datetime.fromisoformat(raw.replace(" ", "T"))
                    if dt.replace(tzinfo=None) < cutoff:
                        continue
                    # Solr refuză date doar cu zi (YYYY-MM-DD); trimitem ISO complet.
                    created = dt.strftime("%Y-%m-%dT%H:%M:%SZ")
                except ValueError:
                    continue
            locality = str(row.get("address_locality_name") or "").split(" > ")[0].strip()
            title = row.get("cor_name") or row.get("occupation") or ""
            jobs.append({
                "title": title.strip(),
                "url": ANOFM_LINK.format(row.get("id")),
                "location": [locality] if locality else ["Sibiu"],
                "date": created,
                "source": ANOFM_LINK.format(row.get("id")),
            })
        if not rows or len(jobs) >= int(data.get("total") or 0):
            break
        page += 1
    return jobs


def build_job(job, scraped_at):
    return {
        "url": job["url"],
        "title": job["title"],
        "company": COMPANY,
        "cif": CIF,
        "location": job["location"] or ["Sibiu"],
        "workmode": "on-site",
        "date": job["date"] or scraped_at,
        "status": "scraped",
    }


def upload(jobs):
    body = json.dumps(jobs, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        UPLOAD_URL, data=body, method="POST",
        headers={"Content-Type": "application/json", "User-Agent": USER_AGENT},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode("utf-8", "replace")


def emit(jobs, args_upload):
    print(json.dumps(jobs, indent=2, ensure_ascii=False))
    if args_upload:
        if jobs:
            print("Uploading...")
            print(upload(jobs))
        else:
            print("No jobs found - nothing to upload.")
    else:
        print("DRY RUN - nothing was sent. Run with --upload to send the jobs.")


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--upload", action="store_true")
    args = parser.parse_args()
    scraped_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    jobs = find_anofm_jobs() + find_website_jobs()
    seen, unique = set(), []
    for job in jobs:
        key = (job["title"].lower(), job["url"])
        if key not in seen:
            seen.add(key)
            unique.append(job)
    print(f"Sursa: ANOFM ({CIF}) + {PAGE}")
    print(f"Anunturi active gasite: {len(unique)}")
    for job in unique:
        print(f"  - {job['title']} | {job['url']} | {job['date']}")
    emit([build_job(j, scraped_at) for j in unique], args.upload)


if __name__ == "__main__":
    main()
