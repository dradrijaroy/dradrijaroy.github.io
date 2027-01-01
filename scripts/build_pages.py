"""Turn data/*.yml into the page fragments in _generated/."""
from html import escape
from pathlib import Path

import yaml

from fetch_publications import latest, render_publications

ROOT = Path(__file__).resolve().parents[1]

FORMATS = {
    "fellowship": "**{name}**, {years}. {place}. {focus}.",
    "projects": "**{title}**. {role}; {funder}. {status}.",
    "teaching": "**{area}**\\\n  {detail}.",
    "skills": "**{area}:** {detail}.",
    "links": "{label}: [{text}]({url})",
}
# (years, heading, rest) for the sections drawn as a timeline
DATED = {
    "education": ("years", "degree", "{place}. {note}."),
    "posts": ("years", "role", "{place}."),
    "training": ("years", "name", "{place}."),
}


def render_section(name: str, cv: dict, print_: bool = False) -> str:
    items = cv[name]
    if name == "profile":
        return "\n\n".join(items) + "\n"
    if name == "languages":
        return ", ".join(items) + "\n"
    if name in DATED:
        when, head, rest = DATED[name]
        if print_:
            return "".join(f"- **{i[head]}**, {i[when]}. {rest.format(**i)}\n" for i in items)
        return "".join(
            f"::: {{.entry}}\n[{i[when]}]{{.when}}\n\n**{i[head]}**\\\n{rest.format(**i)}\n:::\n\n" for i in items)
    fmt = FORMATS.get(name)
    return "".join(f"- {fmt.format(**i) if fmt else i}\n" for i in items)


def render_areas(cv: dict) -> str:
    grouped = {a["key"]: [] for a in cv["areas"]}
    for p in cv["projects"]:
        grouped[p["area"]].append(p)
    out = ""
    for a in cv["areas"]:
        out += f"## {a['title']}\n\n{a['summary']}\n\n"
        for p in grouped[a["key"]]:
            state = "ongoing" if p["status"] != "Completed" else "done"
            out += (f"::: {{.entry}}\n[{p['status']}]{{.when .{state}}}\n\n"
                    f"**{p['title']}**\\\n{p['role']}; {p['funder']}.\n:::\n\n")
    return out


def render_hero(cv: dict) -> str:
    links = '<a class="main" href="Adrija_Roy_CV.pdf">Download CV</a>' + "".join(
        f'<a href="{escape(l["url"])}">{escape(l["label"])}</a>' for l in cv["links"])
    return f"""```{{=html}}
<header class="hero">
<div class="who"><img class="ph" src="images/photo.jpg" alt="Portrait of Dr. Adrija Roy" width="132" height="132">
<div><h1>Dr. Adrija Roy</h1><p>Assistant Professor, Digital Health<br>PHFI Institute of Public Health Sciences, Hyderabad</p></div></div>
<p class="say">Studying how digital health tools work in underserved tribal areas of Andhra Pradesh.</p>
<nav class="lk" aria-label="Contact and profiles">{links}</nav>
</header>
```
"""


def main() -> None:
    cv = yaml.safe_load((ROOT / "data" / "cv.yml").read_text(encoding="utf-8"))
    out = ROOT / "_generated"
    out.mkdir(exist_ok=True)
    for name in cv:
        if name != "areas":
            (out / f"{name}.md").write_text(render_section(name, cv), encoding="utf-8")
        if name in DATED:
            (out / f"{name}_pdf.md").write_text(render_section(name, cv, print_=True), encoding="utf-8")
    (out / "hero.md").write_text(render_hero(cv), encoding="utf-8")
    (out / "research_areas.md").write_text(render_areas(cv), encoding="utf-8")
    pubs = yaml.safe_load((ROOT / "data" / "publications.yml").read_text(encoding="utf-8"))
    (out / "publications.md").write_text(render_publications(pubs), encoding="utf-8")
    recent = render_publications(latest(pubs, 3)).replace("## ", "### ")
    (out / "recent.md").write_text(recent, encoding="utf-8")


if __name__ == "__main__":
    main()
