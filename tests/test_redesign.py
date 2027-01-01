from pathlib import Path
import pytest, yaml
from build_pages import render_section, render_hero, render_areas
from fetch_publications import render_publications, latest

CV = yaml.safe_load((Path(__file__).parents[1] / "data" / "cv.yml").read_text(encoding="utf-8"))
PUB = {"title": "T", "doi": None, "venue": "J", "authors": "Doe J, Roy A, Royce B", "type": "journal-article"}

def test_dated_sections_show_the_years_first():
    block = render_section("posts", CV).split(":::")[1]
    assert block.index("Nov 2026") < block.index("PHFI")

def test_every_project_is_in_exactly_one_area():
    out = render_areas(CV)
    assert all(out.count(p["title"]) == 1 for p in CV["projects"])

def test_project_with_unknown_area_raises():
    with pytest.raises(KeyError):
        render_areas({"areas": CV["areas"], "projects": [{**CV["projects"][0], "area": "nope"}]})

def test_hero_has_one_h1_cv_button_and_all_links():
    out = render_hero(CV)
    assert out.count("<h1") == 1 and "Adrija_Roy_CV.pdf" in out
    assert all(l["url"].replace("&", "&amp;") in out for l in CV["links"])

def test_latest_returns_newest_three_and_skips_undated():
    recs = [{**PUB, "title": str(y), "year": y} for y in (2018, None, 2026, 2024, 2020)]
    assert [r["year"] for r in latest(recs, 3)] == [2026, 2024, 2020]

def test_own_name_is_bold_and_only_own_name():
    out = render_publications([{**PUB, "year": 2020}])
    assert "**Roy A**" in out and "**Royce" not in out

def test_print_version_keeps_one_line_item_per_entry():
    out = render_section("posts", CV, print_=True)
    assert ":::" not in out and len([l for l in out.splitlines() if l.startswith("- ")]) == len(CV["posts"])
