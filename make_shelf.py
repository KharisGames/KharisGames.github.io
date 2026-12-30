"""Index books/<lang>/*.epub|txt into books/books.json with a rough level 1-5.
pip install wordfreq. A "level" you edit by hand is kept."""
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
    text = read(path); words = tokenize(text, lang); common = set(top_n_list(lang, 2000))
    rare = sum(w not in common for w in words) / max(len(words), 1)
    length = len(words) / max(len(re.findall(r"[.!?。！？]+", text)), 1)
    level = 1 + sum(rare > x for x in (.12, .18, .25)) + (length > 20)
    b = old.get(file, {"file": file, "title": path.stem, "author": "", "level": level})
    b.update(lang=lang, rare=round(rare, 3), sentence=round(length, 1))
    books.append(b)
    print(file, "level", b["level"], "rare", b["rare"], "sentence", b["sentence"])
index.write_text(json.dumps(books, ensure_ascii=False, indent=1), "utf-8")
