"""Build the site: src/ -> public/ with <!-- include NAME --> from partials/. Stdlib only."""
import os, re, shutil, sys
from pathlib import Path

INCLUDE = re.compile(r"<!--\s*include\s+([\w-]+)\s*-->")
SKIP = re.compile(r"(<(head|script|style|textarea|pre|select)\b.*?</\2>)", re.S | re.I)
# a tag passes through; a 1-3 letter word followed by a space and a word, quote, bracket or opening tag gets glued
SHORT = re.compile(r"<[^>]+>|(?<![\w&#])(\w{1,3}) (?=[\w„(]|<(?!/))")


def nbsp(html: str) -> str:
    """Glue 1-3 letter words to the next word (Czech typography), text only."""
    parts = SKIP.split(html)
    out = []
    i = 0
    while i < len(parts):
        out.append(SHORT.sub(lambda m: m.group(0) if m.group(1) is None else m.group(1) + "&nbsp;", parts[i]))
        if i + 1 < len(parts):
            out.append(parts[i + 1])  # skipped region verbatim; parts[i + 2] is the tag-name group
        i += 3
    return "".join(out)


def render(html: str, partials: Path, url_path: str) -> str:
    def inc(m):
        f = partials / f"{m.group(1)}.html"
        if not f.exists():
            sys.exit(f"build: missing partial '{m.group(1)}' ({f})")
        return f.read_text(encoding="utf-8")

    html = INCLUDE.sub(inc, html)
    m = re.search(r'<ul class="nav-links".*?</ul>', html, re.S)
    if m:
        nav = re.sub(rf'<a href="{re.escape(url_path)}"(?=[ >])', f'<a href="{url_path}" aria-current="page"', m.group(0))
        html = html[:m.start()] + nav + html[m.end():]
    return nbsp(html)


def url_of(rel: Path) -> str:
    p = "/" + rel.as_posix()[:-len(".html")]
    return p[:-len("index")] if p.endswith("index") else p


def build(src: Path = Path("src"), partials: Path = Path("partials"), out: Path = Path("public")) -> None:
    shutil.rmtree(out, ignore_errors=True)
    n = 0
    for f in sorted(src.rglob("*")):
        if f.is_dir() or f.suffix == ".md":
            continue
        rel = f.relative_to(src)
        dst = out / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if f.suffix == ".html":
            dst.write_text(render(f.read_text(encoding="utf-8"), partials, url_of(rel)), encoding="utf-8")
        else:  # hard link: src/ stays the only copy of images, css and js (wrangler ignores symlinks)
            try:
                os.link(f, dst)
            except OSError:
                shutil.copy2(f, dst)
        n += 1
    print(f"built {n} files -> {out}/")


if __name__ == "__main__":
    build()
