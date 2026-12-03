# VERIFY - checklist inainte de push

1. `python -m unittest discover -s tests -v` trece.
2. `python -m scraper.index` (dry-run) listeaza joburile asteptate.
3. Titlurile ANOFM nu mai contin codul COR (ex. `215202 - ...`).
4. `python -m scraper.validate_jobs --mode content --dry-run` nu raporteaza
   erori de retea si marcheaza ca `EXPIRED` doar anunturile chiar expirate.
5. `docs/company.json` are CIF-ul `10405877`.
6. `scraper/config/company.json` are `scraperFile` catre
   `actions/workflows/job-seeker-ro-spider.yml`.
7. `git status` nu contine `__pycache__`, `.env`, token-uri sau date personale.
8. Dupa `--upload`, verifica:
   `https://api.peviitor.ro/v1/scraper/jobs/?cif=10405877&rows=500`.
