import tempfile, unittest
from pathlib import Path

from build import build, nbsp, render


class RenderTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.partials = Path(self.tmp.name)
        (self.partials / "a.html").write_text("<b>A</b>", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_include_replaced(self):
        self.assertEqual(render("x<!-- include a -->y", self.partials, "/x"), "x<b>A</b>y")
        self.assertEqual(render("x<!--include a-->y", self.partials, "/x"), "x<b>A</b>y")

    def test_missing_partial_fails(self):
        with self.assertRaises(SystemExit) as e:
            render("<!-- include nope -->", self.partials, "/x")
        self.assertIn("nope", str(e.exception))

    def test_nav_current(self):
        html = ('<a class="brand" href="/">V</a><ul class="nav-links" id="menu">'
                '<li><a href="/pro-firmy">F</a></li><li><a href="/o-mne">O</a></li></ul>'
                '<p><a href="/pro-firmy">F2</a></p>')
        out = render(html, self.partials, "/pro-firmy")
        self.assertIn('<li><a href="/pro-firmy" aria-current="page">F</a>', out)
        self.assertIn('<a href="/o-mne">O</a>', out)
        self.assertIn('<p><a href="/pro-firmy">F2</a></p>', out)
        self.assertNotIn("aria-current", render(html, self.partials, "/"))


class NbspTest(unittest.TestCase):
    def test_nbsp_short_words(self):
        self.assertEqual(nbsp("<p>Jsem v Brně a pro firmy</p>"),
                         "<p>Jsem v&nbsp;Brně a&nbsp;pro&nbsp;firmy</p>")

    def test_nbsp_skips_tags_head_script(self):
        for s in ['<a href="/o mne" class="a b">x</a>',
                  "<head><title>Ja a ty</title></head>",
                  "<script>if(a && b) go(a b)</script>",
                  "<style>a b{x:y}</style>",
                  "<textarea>a b</textarea>",
                  "<pre>a b</pre>",
                  "<select><option>v týmech</option></select>",
                  "<p>&amp; x</p>",
                  "<li>Teva</li>"]:
            self.assertEqual(nbsp(s), s)

    def test_nbsp_before_tag(self):
        self.assertEqual(nbsp("<p>a <strong>x</strong></p>"), "<p>a&nbsp;<strong>x</strong></p>")

    def test_nbsp_after_entity(self):
        self.assertEqual(nbsp("<p>x&nbsp;v tom</p>"), "<p>x&nbsp;v&nbsp;tom</p>")

    def test_nbsp_idempotent(self):
        x = "<p>Jsem v Brně a pro firmy, s „námi“ i (s vámi)</p>"
        self.assertEqual(nbsp(nbsp(x)), nbsp(x))


class BuildTest(unittest.TestCase):
    def test_public_contents(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            src, parts, out = t / "src", t / "partials", t / "public"
            (src / "img/logos").mkdir(parents=True); parts.mkdir()
            (src / "index.html").write_text("<p>a b</p>", encoding="utf-8")
            (src / "404.html").write_text("x", encoding="utf-8")
            (src / "_redirects").write_text("/a / 301\n", encoding="utf-8")
            (src / "img/x.webp").write_bytes(b"\x00\x01")
            (src / "img/logos/SOURCES.md").write_text("s", encoding="utf-8")
            out.mkdir(); (out / "stale.html").write_text("old", encoding="utf-8")
            build(src, parts, out)
            files = sorted(str(p.relative_to(out)) for p in out.rglob("*") if p.is_file())
            self.assertEqual(files, ["404.html", "_redirects", "img/x.webp", "index.html"])
            self.assertEqual((out / "img/x.webp").read_bytes(), b"\x00\x01")
            self.assertEqual((out / "index.html").read_text(encoding="utf-8"), "<p>a&nbsp;b</p>")


if __name__ == "__main__":
    unittest.main()
