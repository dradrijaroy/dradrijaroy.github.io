# Profile Site Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Put Dr Adrija Roy's academic profile, with a safe CV download, at https://dradrijaroy.github.io.

**Architecture:** A Quarto website. Facts live once in `data/*.yml`; a pre-render Python script turns them into page fragments used by both the web pages and the CV PDF. A privacy checker gates every publish.

**Tech Stack:** Quarto 1.9 (Typst PDF), Python 3.11 (PyYAML, requests, pypdf, Pillow, pytest), GitHub Pages.

**Spec:** `docs/superpowers/specs/2027-01-01-profile-site-design.md`

## Global Constraints

- Repository `dradrijaroy/dradrijaroy.github.io` is public. No private data in any file, on any branch.
- Never online: phone, street address, date of birth, age, gender, nationality, signature, referees, membership numbers, Aadhaar, certificates, marksheets, marks or scores.
- Only email shown: `adrija.r@phfiiphs.ac.in`.
- Only facts from `CV_Adrija_Roy_Nov2026 (1).pdf` (in `~/Downloads`) or a checked public record. Never copy either source PDF into the repository.
- Pages: Home, Research, Publications, Teaching, CV.
- Stock theme, a very small stylesheet, no display fonts. Readable without JavaScript. All images have alt text.
- Source lives on branch `source`; built site on branch `main`. Nothing is pushed before the user approves the preview.
- Commit messages end with `Co-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com>`.

## Review Focus

1. Private detail inside the PDF or search index, not only in HTML: the checker reads both (Task 1).
2. The same paper from ORCID and the CV with different case, punctuation or DOI form: listed once (Task 3).
3. A paper with no DOI or no year: still listed, no broken link, grouped under "Year not listed" (Task 3).
4. Phone screen (360 px wide): no sideways scroll, menu works (Task 4).
5. A publish run after a failed render or failed check: nothing is pushed (Task 5).

## Skills

| Task | Skills |
|---|---|
| 1 Privacy checker | superpowers:test-driven-development |
| 2 CV data and pages | superpowers:test-driven-development, academic-writer |
| 3 Publications | superpowers:test-driven-development |
| 4 Look and access | design:accessibility-review, claude-in-chrome |
| 5 Publish | superpowers:verification-before-completion |

---

### Task 1: Project setup and privacy checker

**Files:** Create `.gitignore`, `scripts/check_privacy.py`, `tests/test_check_privacy.py`.

**Interfaces:**
- Produces: `find_private(text: str) -> list[str]` (rule names hit); `scan_paths(paths: list[Path]) -> list[str]` (`"file: rule"` lines; reads `.pdf` with pypdf). CLI `python scripts/check_privacy.py PATH...` exits 1 on any hit or on a missing path.

- [ ] **Step 1:** `git branch -m main source`. Run `python -m pytest --version` (install pytest if missing). `.gitignore`: `_site/`, `.quarto/`, `_generated/`, `__pycache__/`, `*.pdf`.
- [ ] **Step 2:** Write failing tests (all values are made up):

```python
@pytest.mark.parametrize("text,rule", [
    ("call 9000000000", "phone"), ("+91 90000 00000", "phone"),
    ("1234 5678 9012", "aadhaar"), ("Date of birth: 01.01.2000", "personal"),
    ("Nationality: X", "personal"), ("Pin- 500000", "address"),
    ("Life Member #1234", "member_no"), ("a@b.com", "email")])
def test_flags_private(text, rule): assert rule in find_private(text)

def test_allows_public_facts():
    ok = "adrija.r@phfiiphs.ac.in ORCID 0000-0002-2351-6259 2023-2026 https://doi.org/10.1000/1234567890"
    assert find_private(ok) == []

def test_missing_path_fails(tmp_path):
    with pytest.raises(FileNotFoundError): scan_paths([tmp_path / "nope"])
```

- [ ] **Step 3:** Run `python -m pytest -q`. Expected: FAIL on import.
- [ ] **Step 4:** Implement. Strip URLs and the ORCID iD before the number rules. Scan directories recursively (html, json, yml, qmd, md, txt, pdf).
- [ ] **Step 5:** Run tests (PASS). Commit.

### Task 2: CV data, photo, pages and PDF

**Files:** Create `data/cv.yml`, `scripts/build_pages.py`, `tests/test_build_pages.py`, `_quarto.yml`, `index.qmd`, `research.qmd`, `teaching.qmd`, `cv.qmd`, `cv-pdf.qmd`, `images/photo.jpg`, `styles.css`.

**Interfaces:**
- Consumes: `scan_paths`.
- Produces: `data/cv.yml` keys `profile, interests, education, posts, training, distinctions, fellowship, projects, teaching, memberships, skills, languages, links`. `render_section(name: str, cv: dict) -> str` (Markdown). `main()` writes `_generated/<name>.md` for each key; set as `pre-render` in `_quarto.yml`.

- [ ] **Step 1:** Write failing tests: `test_education_has_no_marks` (output of `education` has no `%`), `test_memberships_names_only` (no `#`), `test_posts_newest_first` (first post contains `PHFI`), `test_missing_key_raises` (`KeyError`).
- [ ] **Step 2:** Run: FAIL.
- [ ] **Step 3:** Transcribe the CV into `data/cv.yml`, leaving out everything in Global Constraints. Education: PhD, MD (Chancellor's Gold Medal), MBBS (honours subjects); no schools or percentages. Projects keep the CV's role and status words.
- [ ] **Step 4:** Implement `build_pages.py`. Run tests: PASS.
- [ ] **Step 5:** Extract the photo from page 1 only of the CV with pypdf into `images/photo.jpg`. Open it and confirm it is the photo, not the signature.
- [ ] **Step 6:** Write the pages using `{{< include _generated/NAME.md >}}`. `cv-pdf.qmd` uses `format: typst`, `output-file: Adrija_Roy_CV.pdf`, and the same includes as `cv.qmd`. `cv.qmd` links to that file. Write the bio from the CV profile, plainly, with academic-writer.
- [ ] **Step 7:** Run `quarto render`, then `python scripts/check_privacy.py data _site *.qmd`. Expected: exit 0, and `_site/Adrija_Roy_CV.pdf` exists. Read the PDF and confirm it by eye. Commit.

### Task 3: Publications

**Files:** Create `scripts/fetch_publications.py`, `tests/test_publications.py`, `data/publications.yml`, `publications.qmd`.

**Interfaces:**
- Produces: records `{title, authors, venue, year: int|None, doi: str|None, type, source}`; `merge(orcid: list[dict], cv: list[dict]) -> list[dict]`; `render_publications(records) -> str`, called by `build_pages.main()` to write `_generated/publications.md`.

- [ ] **Step 1:** Failing tests: `test_same_doi_url_and_bare_is_one`; `test_same_title_different_case_punctuation_is_one`; `test_preprint_dropped`; `test_no_doi_has_no_link`; `test_no_year_grouped_as_year_not_listed`; `test_years_newest_first`.
- [ ] **Step 2:** Run: FAIL. Implement. Run: PASS.
- [ ] **Step 3:** Fetch `https://pub.orcid.org/v3.0/0000-0002-2351-6259/works` (`Accept: application/json`). Fill authors and venue from Crossref by DOI, or PubMed by title. Generic User-Agent, no personal email. Merge with the five CV papers. Save the YAML; the build makes no network calls.
- [ ] **Step 4:** Write `data/publications_check.md`: count by type; every record with no DOI or no match in Crossref or PubMed; any CV paper missing from ORCID. Do not guess authors. Global Burden of Disease papers: show "GBD Collaborators (incl. Roy A)" only when her authorship is confirmed in the record.
- [ ] **Step 5:** Render, run the privacy check, confirm all five CV papers appear once. Commit.

### Task 4: Look, phone and access check

**Files:** Modify `styles.css`, `_quarto.yml`.

- [ ] **Step 1:** `quarto preview`; open each page in Chrome at 1280 px and 360 px. No sideways scroll; menu opens.
- [ ] **Step 2:** Run design:accessibility-review: alt text, one `h1` per page, heading order, contrast at least 4.5:1, keyboard focus visible, text present with JavaScript off. Fix failures. Commit.
- [ ] **Step 3:** STOP. Give the user the preview address, the CV PDF and `data/publications_check.md`. Get from them: Adrija's yes to text, photo and papers; fellowship status. Apply changes and repeat Task 2 Step 7.

### Task 5: Publish

**Files:** Create `scripts/publish.sh`, `README.md`.

**Interfaces:** Consumes `check_privacy.py` CLI.

- [ ] **Step 1:** `publish.sh` uses `set -euo pipefail` and runs, in order: tests, `quarto render`, privacy check on `data _site *.qmd`, then copies `_site` plus an empty `.nojekyll` into a temporary worktree of `main` (orphan on first run), commits and pushes.
- [ ] **Step 2:** Prove the gate: temporarily add `9000000000` to `index.qmd`, run with `DRY_RUN=1`; expected non-zero exit, no commit on `main`. Remove it; `DRY_RUN=1` exits 0.
- [ ] **Step 3:** README: how to edit `data/`, preview, publish. Commit.
- [ ] **Step 4:** With the user's approval to publish: run `bash scripts/publish.sh` first (so `main` is the default branch), then `git push -u origin source`.
- [ ] **Step 5:** Fetch https://dradrijaroy.github.io and the PDF link; expected 200. If 404 after 10 minutes, Adrija must set Settings > Pages > Deploy from branch `main`, folder `/`.
