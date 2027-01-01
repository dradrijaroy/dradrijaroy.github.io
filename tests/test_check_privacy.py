import pytest
from check_privacy import find_private, scan_paths, scan_words

@pytest.mark.parametrize("text,rule", [
    ("call 9000000000", "phone"), ("+91 90000 00000", "phone"),
    ("1234 5678 9012", "aadhaar"), ("Date of birth: 01.01.2000", "personal"),
    ("Nationality: X", "personal"), ("Pin- 500000", "address"),
    ("Life Member #1234", "member_no"), ("a@b.com", "email")])
def test_flags_private(text, rule):
    assert rule in find_private(text)

def test_allows_public_facts():
    ok = "adrija.r@phfiiphs.ac.in ORCID 0000-0002-2351-6259 2023-2026 https://doi.org/10.1000/1234567890"
    assert find_private(ok) == []

def test_missing_path_fails(tmp_path):
    with pytest.raises(FileNotFoundError):
        scan_paths([tmp_path / "nope"])

def test_directory_hit_names_the_file(tmp_path):
    (tmp_path / "a.html").write_text("9000000000", encoding="utf-8")
    assert scan_paths([tmp_path]) == [f"{tmp_path / 'a.html'}: phone"]

def test_flags_bare_birth_style_date():
    assert "personal" in find_private("born 01.01.2000")

def test_private_words_are_found_in_any_file(tmp_path):
    f = tmp_path / "code.py"
    f.write_text("x = 'Madeupville'", encoding="utf-8")
    assert scan_words([f], ["madeupville"]) == [f"{f}: private_word"]
