# HENDRICKSON ROMANIA SRL - scraper peviitor.ro

Scraper Python pentru joburile publicate de **HENDRICKSON ROMANIA SRL** (CIF `10405877`) pe
[ANOFM mediere](https://mediere.anofm.ro) si pe pagina oficiala
[Hendrickson - Romania](https://www.hendrickson-intl.com/en-eu/work-for-us/europe-job-pages/work-for-us-romania).
Joburile sunt publicate in API-ul [peviitor.ro](https://api.peviitor.ro).

## Ce face

1. Citeste ofertele active din API-ul public ANOFM, filtrate dupa CIF.
2. Citeste tabelul de joburi de pe pagina oficiala Hendrickson.
3. Elimina codul COR din titlul ofertelor ANOFM (ex. `215202 - INGINER AUTOMATIST`
   devine `INGINER AUTOMATIST`).
4. Ignora ofertele expirate sau mai vechi de 180 de zile.
5. Publica joburile in `POST /v1/scraper/jobs/upload/`.
6. Sterge din peviitor doar joburile proprii (prefixele ANOFM si Hendrickson)
   care nu mai apar in sursa sau raspund cu 404/410; daca pagina Hendrickson
   este indisponibila, joburile ei nu sunt sterse.
7. Regenereaza `docs/jobs.md`, `docs/company.json`, `docs/index.html`.

## Rulare

```bash
python -m unittest discover -s tests -v
python -m scraper.index               # dry-run
python -m scraper.index --upload      # publicare + cleanup
```

Fara dependinte externe; necesita Python 3.9+.

## Structura

- `scraper/index.py` - orchestrare.
- `scraper/anaf.py` - citirea ANOFM + curatarea titlurilor.
- `scraper/website.py` - citirea paginii oficiale Hendrickson.
- `scraper/api.py` - API-ul peviitor (upload, delete, company core).
- `scraper/job_validator.py`, `scraper/validate_jobs.py` - verificare joburi.
- `scraper/recover.py` - refacerea documentului de companie.
- `scraper/markdown_generator.py` - generarea paginii `docs/`.
- `scraper/config/` - `company.json`, `scraper.json`.
- `tests/` - teste unitare, fara retea.
- `docs/` - pagina GitHub Pages.
- `ai/` - note de mentenanta.

## Workflow-uri

| Workflow | Rol |
| --- | --- |
| `job-seeker-ro-spider.yml` | ruleaza zilnic scraperul si publica joburile |
| `automation-testing.yml` | teste la push/PR + verificare company core |
| `job-deep-validate.yml` | verificare saptamanala a URL-urilor de job |
| `automation-template-sync-check.yml` | verifica fisierele obligatorii de template |
| `job-recovery-from-disaster.yml` | reface compania in company core la nevoie |

## Linkuri

- [Company JSON](docs/company.json)
- [Jobs](docs/jobs.md)
- [Pagina](docs/index.html)
- [peviitor.ro](https://api.peviitor.ro/v1/scraper/jobs/?cif=10405877)
