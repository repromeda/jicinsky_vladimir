"""Checks on the built site (src/ + partials/ -> temp dir)."""
import contextlib, io, json, re, tempfile, unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

from build import build

ROOT = Path(__file__).resolve().parent.parent


class SiteTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name) / "public"
        with contextlib.redirect_stdout(io.StringIO()):
            build(ROOT / "src", ROOT / "partials", cls.out)
        cls.pages = {p.name: p.read_text(encoding="utf-8") for p in cls.out.glob("*.html")}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def file_for(self, path):
        if path == "/" or path.endswith("/"):
            return self.out / path.lstrip("/") / "index.html"
        f = self.out / path.lstrip("/")
        return f if f.suffix else f.with_suffix(".html")

    def test_internal_links_resolve(self):
        for name, html in self.pages.items():
            for ref in re.findall(r'(?:href|src)="(/(?!/)[^"]*)"', html):
                u = urlsplit(ref)
                target = self.file_for(u.path)
                self.assertTrue(target.exists(), f"{name}: {ref} -> missing {target.name}")
                if u.fragment and target.suffix == ".html":
                    self.assertIn(f'id="{u.fragment}"', target.read_text(encoding="utf-8"), f"{name}: {ref}")
            for frag in re.findall(r'href="#([^"]+)"', html):
                self.assertIn(f'id="{frag}"', html, f"{name}: #{frag}")

    def test_no_stale_links(self):
        for name, html in self.pages.items():
            for bad in ("/draft", 'href="/#kontakt"', 'href="/#o-mne"', 'href="/?tema='):
                self.assertNotIn(bad, html, name)

    def test_tema_values_match_options(self):
        options = set(re.findall(r"<option>(.*?)</option>", self.pages["o-mne.html"]))
        self.assertIn("Osobní koučink", options)
        for name, html in self.pages.items():
            for v in re.findall(r"[?&]tema=([^#\"&]+)", html):
                self.assertIn(unquote(v), options, f"{name}: {v}")

    def test_one_h1_and_jsonld(self):
        for name, html in self.pages.items():
            self.assertEqual(len(re.findall(r"<h1[ >]", html)), 1, name)
            for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
                json.loads(block)

    def test_form_only_on_o_mne(self):
        self.assertEqual([n for n, h in self.pages.items() if 'id="contact-form"' in h], ["o-mne.html"])

    def test_homepage_forwards_old_anchors(self):
        js = (self.out / "site.js").read_text(encoding="utf-8")
        self.assertIn("'/o-mne'", js)
        self.assertIn("#kontakt", js)

    def test_nav_current_on_each_page(self):
        for name, path in [("pro-firmy.html", "/pro-firmy"), ("pro-jednotlivce.html", "/pro-jednotlivce"), ("o-mne.html", "/o-mne")]:
            self.assertIn(f'<a href="{path}" aria-current="page">', self.pages[name], name)
            self.assertEqual(self.pages[name].count('aria-current="page"'), 1, name)
        self.assertNotIn('aria-current="page"', self.pages["index.html"])


if __name__ == "__main__":
    unittest.main()
