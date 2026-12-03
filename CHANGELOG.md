# Changelog

Toate modificarile notabile ale proiectului sunt documentate aici.
Formatul urmeaza [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [2.0.0] - 2026-12-03

### Changed

- Restructurare conform `18-scraper-components.md`: cod in `scraper/`
  (`index.py`, `anaf.py`, `website.py`, `api.py`, `job_validator.py`,
  `validate_jobs.py`, `markdown_generator.py`, `recover.py`, `config/`),
  teste, `docs/`, `ai/`.
- Workflow-uri separate: `job-seeker-ro-spider.yml`, `automation-testing.yml`,
  `job-deep-validate.yml`, `automation-template-sync-check.yml`,
  `job-recovery-from-disaster.yml`.
- Titlurile ANOFM sunt publicate fara codul COR din fata.

### Added

- Citirea joburilor de pe pagina oficiala Hendrickson, pe langa ANOFM.
- Stergerea automata a joburilor expirate sau disparute din sursa, limitata la
  prefixele acestei firme; pagina Hendrickson indisponibila nu duce la stergeri.
- Validare `head`/`content` prin `python -m scraper.validate_jobs`.
- Pagina de prezentare `docs/index.html`, generata impreuna cu `docs/jobs.md`.

## [1.0.0] - 2026-11-30

### Added

- Scraper Python pentru HENDRICKSON ROMANIA SRL (CIF `10405877`), surse ANOFM si site oficial.
- Publicare in peviitor si workflow zilnic.
