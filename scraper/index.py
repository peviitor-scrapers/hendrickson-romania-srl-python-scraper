"""Punctul de intrare al scraperului HENDRICKSON ROMANIA SRL.

Flux:
  1. citeste ofertele din ANOFM (CIF 10405877);
  2. citeste joburile de pe pagina oficiala Hendrickson (Europa / Romania);
  3. combina si deduplica joburile, apoi construieste payload-ul;
  4. cu `--upload`, urca joburile si sterge joburile expirate ale surselor
     care au putut fi citite;
  5. regenereaza `docs/jobs.md`, `docs/company.json` si `docs/index.html`.
"""

import argparse
import datetime
import json
import pathlib
import sys

from . import api
from .anaf import find_jobs as find_anofm_jobs
from .config import company_config, scraper_config
from .markdown_generator import generate_index_html, generate_jobs_markdown
from .website import find_jobs as find_website_jobs

CIF = company_config["id"]
COMPANY = company_config["company"]
LOCATION = company_config["location"]
ANOFM_PREFIX = scraper_config["jobDetailsPrefix"]
PREFIXES = scraper_config.get("jobDetailsPrefixes") or [ANOFM_PREFIX]


def map_to_job(raw_job, scraped_at):
    return {
        "url": raw_job["url"],
        "title": raw_job["title"],
        "company": COMPANY,
        "cif": CIF,
        "location": raw_job.get("location") or list(LOCATION),
        "workmode": "on-site",
        "date": scraped_at,
        "status": "scraped",
    }


def company_document(scraped_at):
    return {
        "id": CIF,
        "company": COMPANY,
        "brand": company_config.get("brand"),
        "status": company_config.get("status") or "activ",
        "location": list(LOCATION),
        "website": company_config.get("website") or [],
        "career": company_config.get("career") or [],
        "scraperFile": company_config.get("scraperFile"),
        "lastScraped": scraped_at,
    }


def cleanup_prefixes(website_jobs):
    """Prefixele pentru care sursa a fost citita cu succes."""
    if website_jobs is None:
        return [ANOFM_PREFIX]
    return PREFIXES


def cleanup(cif, fresh, prefixes, dry_run=False):
    """Curata fiecare prefix separat (API-ul primeste un singur prefix)."""
    found, failed = [], []
    for prefix in prefixes:
        urls, errors = api.cleanup_stale(cif, fresh, prefix, dry_run=dry_run)
        found.extend(urls)
        failed.extend(errors)
    return found, failed


def merge_jobs(anofm_jobs, website_jobs):
    jobs, seen = [], set()
    for job in list(anofm_jobs) + list(website_jobs or []):
        if job["url"] in seen:
            continue
        seen.add(job["url"])
        jobs.append(job)
    return jobs


def write_docs(root, jobs, scraped_at):
    company = company_document(scraped_at)
    docs = root / "docs"
    docs.mkdir(exist_ok=True)
    (docs / "company.json").write_text(
        json.dumps(company, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (docs / "jobs.md").write_text(
        generate_jobs_markdown(company, jobs), encoding="utf-8")
    (docs / "index.html").write_text(
        generate_index_html(company, jobs), encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Scraper HENDRICKSON ROMANIA SRL pentru peviitor.ro",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--upload", action="store_true", help="urca joburile in peviitor")
    args = parser.parse_args(argv)

    root = pathlib.Path(__file__).resolve().parents[1]
    scraped_at = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    print(f"=== Sursa ANOFM + pagina Hendrickson, CIF {CIF} ===")
    try:
        anofm_jobs = find_anofm_jobs()
    except RuntimeError as exc:
        print(f"EROARE: {exc}")
        print("Joburile existente nu au fost modificate.")
        return 1
    website_jobs = find_website_jobs()
    if website_jobs is None:
        print("AVERTISMENT: pagina Hendrickson indisponibila - joburile site-ului nu au fost modificate.")
    jobs = merge_jobs(anofm_jobs, website_jobs)
    print(f"Joburi gasite: {len(jobs)} (ANOFM {len(anofm_jobs)}, site {len(website_jobs or [])})")
    for job in jobs:
        print(f"  - {job['title']} | {job.get('date', '')} | {job['url']}")

    payload = [map_to_job(job, scraped_at) for job in jobs]
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    fresh = {job["url"] for job in jobs}
    prefixes = cleanup_prefixes(website_jobs)

    if args.upload:
        if payload:
            print("Uploading...")
            print(api.upload_jobs(payload))
        else:
            print("Niciun job nou - nu s-a urcat nimic.")
        deleted, failed = cleanup(CIF, fresh, prefixes)
        print(f"Joburi expirate sterse: {len(deleted)}")
        for url in deleted:
            print(f"  - {url}")
        for url, error in failed:
            print(f"  ! {url}: {error}")
    else:
        stale, _ = cleanup(CIF, fresh, prefixes, dry_run=True)
        print(f"DRY RUN - nimic trimis. Joburi expirate care ar fi sterse: {len(stale)}")
        for url in stale:
            print(f"  - {url}")

    write_docs(root, payload, scraped_at)
    print("Actualizat docs/ (company.json, jobs.md, index.html).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
