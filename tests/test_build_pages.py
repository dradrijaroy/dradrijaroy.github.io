from pathlib import Path
import pytest, yaml
from build_pages import render_section

CV = yaml.safe_load((Path(__file__).parents[1] / "data" / "cv.yml").read_text(encoding="utf-8"))

def test_education_has_no_marks():
    assert "%" not in render_section("education", CV)

def test_memberships_names_only():
    assert "#" not in render_section("memberships", CV)

def test_posts_newest_first():
    first = [l for l in render_section("posts", CV).splitlines() if l.startswith("- ")][0]
    assert "PHFI" in first

def test_missing_key_raises():
    with pytest.raises(KeyError):
        render_section("education", {})

def test_awaited_certificate_is_stated():
    assert "certificate awaited" in render_section("training", CV)
