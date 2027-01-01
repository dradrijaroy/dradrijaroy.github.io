"""Run by hand to refresh data/publications.yml. The site build never calls this."""
import html
import re
import time
from pathlib import Path

import requests
import yaml

ROOT = Path(__file__).resolve().parents[1]
ORCID_ID = "0000-0002-2351-6259"
HEADERS = {"User-Agent": "profile-site-build", "Accept": "application/json"}

# Papers listed in the CV. DOIs are looked up, never typed from memory.
CV_PAPERS = [
    "Digital interventions for childhood malnutrition in a tribal area of Andhra Pradesh: Understanding the problem through a health system perspective",
    "Impact of COVID-19 epidemic curtailment strategies in selected Indian states: An analysis by reproduction number and doubling time with incidence modelling",
    "Data Science Methods to Develop Decision Support Systems for Real-time Monitoring of COVID-19 Outbreak",
    "Mental health implications of COVID-19 pandemic and its response in India",
    "Exploring spatial clusters of caesarean sections across India: Insights from National Family Health Survey data",
]
CV_FALLBACK = {CV_PAPERS[0]: {"year": 2024, "venue": "Indian Journal of Community Medicine", "authors": "Roy A"}}


def _doi(value):
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", value.strip()).lower() if value else None


def _title(value):
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


def _is_preprint(r):
    return r["type"] in ("preprint", "other") or (_doi(r["doi"]) or "").startswith("10.1101/")


def merge(orcid: list[dict], cv: list[dict]) -> list[dict]:
    out, dois, titles = [], set(), set()
    for r in orcid + cv:
        doi, title = _doi(r["doi"]), _title(r["title"])
        if _is_preprint(r) or (doi and doi in dois) or title in titles:
            continue
        out.append({**r, "doi": doi})
        titles.add(title)
        if doi:
            dois.add(doi)
    return out


def latest(records: list[dict], n: int) -> list[dict]:
    return sorted((r for r in records if r["year"]), key=lambda r: -r["year"])[:n]


def render_publications(records: list[dict]) -> str:
    years = sorted({r["year"] for r in records}, key=lambda y: (y is None, -(y or 0)))
    blocks = []
    for year in years:
        lines = [f"## {year or 'Year not listed'}", ""]
        for r in sorted((r for r in records if r["year"] == year), key=lambda r: r["title"]):
            parts = [re.sub(r"\bRoy A\b", "**Roy A**", r["authors"]).rstrip("."), r["title"].rstrip(".?!") + (r["title"][-1] if r["title"][-1] in "?!" else ""),
                     f"*{r['venue']}*" if r["venue"] else ""]
            line = "- " + ". ".join(p for p in parts if p).replace("?.", "?") + "."
            if r["doi"]:
                line += f" [doi:{r['doi']}](https://doi.org/{r['doi']})"
            lines.append(line)
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks) + "\n"


def _get(url, **params):
    response = requests.get(url, params=params, headers=HEADERS, timeout=30)
    response.raise_for_status()
    time.sleep(0.5)
    return response.json()


def _from_crossref(item):
    date = item.get("issued", {}).get("date-parts", [[None]])[0][0]
    authors = [f"{a.get('family', a.get('name', ''))} {''.join(p[0] for p in re.split(r'[ .-]+', a.get('given', '')) if p)}".strip()
               for a in item.get("author", [])]
    if len(authors) > 6:
        mine = [a for a in authors[6:] if a.startswith("Roy A")]
        authors = authors[:6] + (["..."] + mine if mine else []) + ["et al"]
    return {"authors": ", ".join(authors), "year": date,
            "venue": html.unescape((item.get("container-title") or [""])[0]), "doi": item.get("DOI")}


def _find_by_title(title):
    hits = _get("https://api.crossref.org/works", **{"query.bibliographic": title, "rows": 5})["message"]["items"]
    return next((h for h in hits if _title((h.get("title") or [""])[0]) == _title(title)
                 and h.get("type") == "journal-article"), None)


def main():
    notes, orcid, cv = [], [], []
    for group in _get(f"https://pub.orcid.org/v3.0/{ORCID_ID}/works")["group"]:
        work = group["work-summary"][0]
        ids = (group.get("external-ids") or {}).get("external-id", [])
        doi = next((i["external-id-value"] for i in ids if i["external-id-type"] == "doi"), None)
        year = ((work.get("publication-date") or {}).get("year") or {}).get("value")
        r = {"title": html.unescape(work["title"]["title"]["value"]), "doi": _doi(doi),
             "year": int(year) if year else None, "type": work["type"], "authors": "",
             "venue": (work.get("journal-title") or {}).get("value", ""), "source": "ORCID"}
        if r["doi"] and not _is_preprint(r):
            try:
                found = _from_crossref(_get(f"https://api.crossref.org/works/{r['doi']}")["message"])
                r.update(authors=found["authors"], venue=found["venue"] or r["venue"])
            except requests.HTTPError:
                notes.append(f"Not found in Crossref: {r['title']} ({r['doi']})")
        orcid.append(r)
    for title in CV_PAPERS:
        hit = _find_by_title(title)
        base = {"title": title, "type": "journal-article", "source": "CV", "doi": None,
                "year": None, "venue": "", "authors": "", **CV_FALLBACK.get(title, {})}
        if hit:
            base.update(_from_crossref(hit))
        else:
            notes.append(f"CV paper with no exact Crossref match: {title}")
        cv.append(base)
        if _title(title) not in {_title(o["title"]) for o in orcid} and (_doi(base["doi"]) not in {o["doi"] for o in orcid}):
            notes.append(f"CV paper missing from ORCID: {title}")
    records = merge(orcid, cv)
    (ROOT / "data" / "publications.yml").write_text(
        yaml.safe_dump(records, allow_unicode=True, sort_keys=False, width=1000), encoding="utf-8")
    notes += [f"No DOI: {r['title']}" for r in records if not r["doi"]]
    notes += [f"No author list: {r['title']}" for r in records if not r["authors"]]
    head = (f"# Paper list check\n\n{len(records)} papers on the site. The CV says 30+. "
            "Please send the missing ones (a Google Scholar export is enough).\n\n")
    (ROOT / "data" / "publications_check.md").write_text(head + "".join(f"- {n}\n" for n in notes), encoding="utf-8")
    print(len(records), "records")


if __name__ == "__main__":
    main()
