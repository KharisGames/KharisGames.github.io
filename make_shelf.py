"""Index books/<lang>/*.epub|txt into books/books.json with a rough level 1-5.
pip install wordfreq. An "override" you add by hand sets the level."""
import html, json, pathlib, re, zipfile
from wordfreq import tokenize, top_n_list

root = pathlib.Path("books"); index = root / "books.json"
old = {b["file"]: b for b in json.loads(index.read_text("utf-8"))} if index.exists() else {}

def read(path):
    if path.suffix == ".txt":
        return path.read_text("utf-8")
    with zipfile.ZipFile(path) as z:
        pages = [z.read(n).decode("utf-8", "ignore") for n in z.namelist() if n.endswith(("html", "htm"))]
    return html.unescape(re.sub(r"<[^>]+>", " ", " ".join(pages)))

books = []
for path in sorted(root.glob("*/*")):
    if path.suffix not in (".epub", ".txt"):
        continue
    lang, file = path.parent.name, path.relative_to(root).as_posix()
    text = read(path)
    text = re.split(r"\*\*\* ?START OF TH(?:E|IS) PROJECT GUTENBERG.*?\*\*\*", text, flags=re.S)[-1]
    text = re.split(r"\*\*\* ?END OF TH(?:E|IS) PROJECT GUTENBERG", text)[0]
    # Skip names: words that only ever appear capitalised
    found = re.findall(r"[^\W\d_]+", text)
    names = {w.lower() for w in found if w[0].isupper()} - {w for w in found if w.islower()}
    words = [w for w in tokenize(text, lang) if w not in names and not w.isdigit()]
    common = set(top_n_list(lang, 5000))
    rare = sum(w not in common for w in words) / max(len(words), 1)
    length = len(words) / max(len(re.findall(r"[.!?。！？]+", text)), 1)
    auto = min(5, 1 + sum(rare > x for x in (.10, .15, .22, .35)) + (length > 20))
    b = old.get(file, {"file": file, "title": path.stem, "author": ""})
    # Set "override" by hand in books.json to fix a level
    b.update(lang=lang, level=b.get("override", auto), rare=round(rare, 3), sentence=round(length, 1))
    books.append(b)
    print(file, "level", b["level"], "rare", b["rare"], "sentence", b["sentence"])
index.write_text(json.dumps(books, ensure_ascii=False, indent=1), "utf-8")
