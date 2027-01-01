from fetch_publications import merge, render_publications

def rec(title="A study", doi=None, year=2020, type="journal-article", authors="Roy A", venue="J"):
    return {"title": title, "doi": doi, "year": year, "type": type, "authors": authors, "venue": venue, "source": "t"}

def test_same_doi_url_and_bare_is_one():
    assert len(merge([rec("X", "10.1/ABC")], [rec("Y", "https://doi.org/10.1/abc")])) == 1

def test_same_title_different_case_punctuation_is_one():
    assert len(merge([rec("Masks in COVID-19: Right?")], [rec("masks in covid 19 right")])) == 1

def test_preprint_dropped():
    assert merge([rec(type="other", doi="10.1101/2020.1")], [rec(title="B", type="preprint")]) == []

def test_no_doi_has_no_link():
    assert "doi.org" not in render_publications([rec()])

def test_no_year_grouped_as_year_not_listed():
    assert "## Year not listed" in render_publications([rec(year=None)])

def test_years_newest_first():
    out = render_publications([rec("a", year=2018), rec("b", year=2024), rec("c", year=None)])
    assert out.index("2024") < out.index("2018") < out.index("Year not listed")

def test_missing_authors_not_invented():
    assert render_publications([rec(authors="")]).count("Roy A") == 0
