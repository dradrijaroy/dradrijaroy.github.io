# Profile site of Dr. Adrija Roy

Facts live in `data/cv.yml`. The site and the CV PDF are both built from it.

This repository is public. Never add phone numbers, addresses, birth date, ID numbers,
certificates, marks, referees or signatures.

- Preview: `python scripts/build_pages.py` then `quarto preview`
- Refresh papers: `python scripts/fetch_publications.py`, then read `data/publications_check.md`
- Check without publishing: `bash scripts/publish.sh`
- Publish: `bash scripts/publish.sh --publish`
- Keep a local, untracked `.private_words` file (one private string per line); the check uses it.
