# Note pentru mentenanta (AI)

## Identitate

- Firma: **HENDRICKSON ROMANIA SRL**, CIF `10405877`.
- Surse:
  - API-ul public ANOFM `vw_public_job_posting`, filtrat dupa
    `employer_tax_code = 10405877`;
  - pagina oficiala Hendrickson `https://www.hendrickson-intl.com/en-eu/work-for-us/europe-job-pages/work-for-us-romania`.

## Fisiere

| Fisier | Rol |
| --- | --- |
| `scraper/config/company.json` | identitatea firmei (sursa unica de adevar) |
| `scraper/config/scraper.json` | sursele, prefixele URL, limita de 180 de zile |
| `scraper/anaf.py` | citirea ofertelor ANOFM + eliminarea codului COR |
| `scraper/website.py` | citirea tabelului de pe pagina Hendrickson |
| `scraper/api.py` | upload, stergere, citire joburi si companie |
| `scraper/index.py` | orchestrare + regenerarea `docs/` |
| `scraper/validate_jobs.py` | verificare/stergere joburi expirate |
| `scraper/recover.py` | refacerea companiei in company core |

## Comenzi utile

```bash
python -m unittest discover -s tests -v
python -m scraper.index --upload
python -m scraper.validate_jobs --mode content --dry-run
python -m scraper.recover --dry-run
curl -s "https://api.peviitor.ro/v1/scraper/jobs/?cif=10405877&rows=500"
```

## Reguli

- Nu sterge joburi din afara prefixelor
  `https://mediere.anofm.ro/app/module/mediere/job/` si
  `https://www.hendrickson-intl.com/en-eu/`.
- Daca ANOFM este indisponibil, scraperul iese cu eroare si **nu** atinge
  joburile existente.
- Daca pagina Hendrickson este indisponibila, joburile ei nu se sterg.
- Titlurile ANOFM se publica fara codul COR din fata.
- Nu include nume de persoane, telefoane personale sau date din CV-uri.
