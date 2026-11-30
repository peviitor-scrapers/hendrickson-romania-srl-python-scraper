# hendrickson-romania-srl-python-scraper

Scraper Python pentru joburile **HENDRICKSON ROMANIA SRL** (CIF `10405877`), trimise catre
[peviitor.ro](https://peviitor.ro).

Surse:
- [ANOFM dupa CIF](https://mediere.anofm.ro/app/module/mediere/job/3452696) — runnerul central are `scraperFile`, dar API-ul peviitor nu primeste joburile (404 pentru acest CIF).
- [pagina oficiala Romania](https://www.hendrickson-intl.com/en-eu/work-for-us/europe-job-pages/work-for-us-romania).

## Cum functioneaza

1. Descarca pagina/API-ul oficial (numai GET/POST publice, fara autentificare).
2. Extrage anunturile si titlurile, cu URL-ul paginii sursa.
3. Verifica vechimea acolo unde sursa ofera o data; altfel o raporteaza.
4. Afiseaza joburile in format peviitor; le trimite doar cu `--upload`.

## Rulare

```bash
python scraper.py            # dry run
python scraper.py --upload   # trimite joburile catre API
```

Workflow-ul `.github/workflows/scrape.yml` ruleaza zilnic si la `workflow_dispatch`.
