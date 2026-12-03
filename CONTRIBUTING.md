# Contributing

## Rulare locala

```bash
python -m unittest discover -s tests -v
python -m scraper.index               # dry-run
python -m scraper.index --upload      # publicare in peviitor
```

Nu sunt necesare dependinte externe (Python 3.9+).

## Structura

- `scraper/` - codul: `index.py` (orchestrare), `anaf.py` (sursa ANOFM),
  `website.py` (pagina oficiala Hendrickson), `api.py` (API-ul peviitor),
  `job_validator.py` + `validate_jobs.py` (verificare/stergere joburi
  expirate), `markdown_generator.py` (`docs/`).
- `scraper/config/company.json` - identitatea firmei (sursa unica de adevar).
- `scraper/config/scraper.json` - sursele, prefixele URL-urilor, limite.
- `tests/` - teste unitare si de consistenta (fara retea).
- `docs/` - pagina GitHub Pages generata.
- `ai/` - note pentru mentenanta cu ajutorul agentilor AI.

## Reguli

- Nu modifica manual `docs/jobs.md`, `docs/company.json` sau `docs/index.html`;
  sunt regenerate de scraper.
- Stergerea joburilor se face numai pentru URL-urile de sub
  `jobDetailsPrefixes`, ca sa nu fie afectate joburile altor surse pe acelasi CIF.
- Daca pagina Hendrickson nu poate fi citita, joburile ei nu se sterg.
- Orice modificare de cod trebuie sa treaca `python -m unittest discover -s tests`.
- Nu commit-a date personale, token-uri sau fisiere de cache.
