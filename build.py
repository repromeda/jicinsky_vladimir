# prev branch only: the old site has no build, Pages runs `python3 build.py`; copy the pages to public/
import pathlib, shutil
shutil.rmtree("public", ignore_errors=True)
pathlib.Path("public").mkdir()
for f in ("index.html", "index-2.html"):
    shutil.copy(f, "public")
