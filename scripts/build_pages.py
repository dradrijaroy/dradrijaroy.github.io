"""Turn data/*.yml into the page fragments in _generated/."""
from pathlib import Path

import yaml

from fetch_publications import render_publications

ROOT = Path(__file__).resolve().parents[1]

FORMATS = {
    "education": "**{degree}**, {years}. {place}. {note}.",
    "posts": "**{role}**, {years}. {place}.",
    "training": "**{name}**, {years}. {place}.",
    "fellowship": "**{name}**, {years}. {place}. {focus}.",
    "projects": "**{title}**. {role}; {funder}. {status}.",
    "teaching": "**{area}:** {detail}.",
    "skills": "**{area}:** {detail}.",
    "links": "{label}: [{text}]({url})",
}


def render_section(name: str, cv: dict) -> str:
    items = cv[name]
    if name == "profile":
        return "\n\n".join(items) + "\n"
    if name == "languages":
        return ", ".join(items) + "\n"
    fmt = FORMATS.get(name)
    return "".join(f"- {fmt.format(**i) if fmt else i}\n" for i in items)


def main() -> None:
    cv = yaml.safe_load((ROOT / "data" / "cv.yml").read_text(encoding="utf-8"))
    out = ROOT / "_generated"
    out.mkdir(exist_ok=True)
    for name in cv:
        (out / f"{name}.md").write_text(render_section(name, cv), encoding="utf-8")
    pubs = yaml.safe_load((ROOT / "data" / "publications.yml").read_text(encoding="utf-8"))
    (out / "publications.md").write_text(render_publications(pubs), encoding="utf-8")


if __name__ == "__main__":
    main()
