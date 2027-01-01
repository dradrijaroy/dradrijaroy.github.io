"""Fail if anything private is about to be published."""
import re
import sys
from pathlib import Path

ALLOWED_EMAILS = {"adrija.r@phfiiphs.ac.in"}
TEXT_TYPES = {".html", ".json", ".yml", ".yaml", ".qmd", ".md", ".txt", ".xml"}
SKIP_DIRS = {"site_libs"}  # Quarto's own vendor code

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
URL = re.compile(r"https?://\S+?(?=[\s\"'<>)\]]|$)")
DOI = re.compile(r"\b10\.\d{4,9}/[^\s\"'<>]+")
ORCID = re.compile(r"\b\d{4}-\d{4}-\d{4}-\d{3}[\dX]\b")
RULES = {
    "phone": re.compile(r"(?<![\w.])(?:\+91[ -]?)?[6-9]\d{4}[ -]?\d{5}(?![\w])"),
    "aadhaar": re.compile(r"(?<![\w.-])\d{4}[ -]?\d{4}[ -]?\d{4}(?![\w-])"),
    "personal": re.compile(r"date of birth|nationality\s*:|gender\s*:|\bage\s*:|aadhaar|\b\d{2}\.\d{2}\.(?:19|20)\d{2}\b", re.I),
    "address": re.compile(r"\bpin[\s:-]+\d{6}\b|present address|permanent address", re.I),
    "member_no": re.compile(r"#\s?(?:L/)?\d{4}|\bL/\d{4}/[A-Z]{2}/\d+"),
}


def find_private(text: str) -> list[str]:
    hits = []
    if any(m.lower().rstrip(".") not in ALLOWED_EMAILS for m in EMAIL.findall(text)):
        hits.append("email")
    bare = ORCID.sub(" ", DOI.sub(" ", URL.sub(" ", text)))
    hits += [name for name, rx in RULES.items() if rx.search(bare)]
    return hits


def scan_words(files: list[Path], words: list[str]) -> list[str]:
    """Exact private strings, kept in the untracked .private_words file."""
    return [f"{f}: private_word" for f in files
            if any(w.lower() in _read(Path(f)).lower() for w in words)]


def _read(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        from pypdf import PdfReader
        return "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
    return path.read_text(encoding="utf-8", errors="replace")


def scan_paths(paths: list[Path]) -> list[str]:
    found = []
    for root in map(Path, paths):
        if not root.exists():
            raise FileNotFoundError(root)
        files = [root] if root.is_file() else sorted(
            f for f in root.rglob("*")
            if f.is_file() and f.suffix.lower() in TEXT_TYPES | {".pdf"}
            and not SKIP_DIRS & set(f.relative_to(root).parts))
        for f in files:
            found += [f"{f}: {rule}" for rule in find_private(_read(f))]
    return found


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: check_privacy.py PATH...")
    problems = scan_paths(sys.argv[1:])
    words_file = Path(".private_words")
    if words_file.exists():
        import subprocess
        tracked = subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=True).stdout.split("\n")
        built = [str(f) for f in Path("_site").rglob("*") if f.suffix in TEXT_TYPES | {".pdf"}]
        files = [Path(f) for f in tracked + built if f and Path(f).suffix != ".jpg"]
        problems += scan_words(files, [w for w in words_file.read_text(encoding="utf-8").splitlines() if w.strip()])
    else:
        print("warning: no .private_words file; exact private strings not checked")
    print("\n".join(problems) or "privacy check: clean")
    sys.exit(1 if problems else 0)
