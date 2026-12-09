# Redesign (front door + 3-column audience pages) and a small build step

-- claude opus 5.5, 2026-12-09

## Why

- Goal: SEO and sharing one link per audience (firmy / jednotlivci) on LinkedIn and Google.
- Pages were one long column of text ("dlouhá nudle"). Homepage carried everything.
- Shared blocks (header, footer, sidebar contact, client logos) now repeat on 4 pages; copy-paste drifts.

## What (agreed with Martin in the spike, `/draft/*`)

- `/` = front door only: hero (h1, sub, portrait, lead, short text) + two "doors": Pro jednotlivce (light blue) and Pro firmy a organizace (dark blue --a800 #004961, hover --a700, white text). Footer row: O mně, phone, e-mail, CTA. No form, no "O mně" text.
- `/pro-firmy`, `/pro-jednotlivce`: one page per audience, no per-service subpages (add later when a service passes ~600 words).
  - Left column, sticky: topics on the page (active one highlighted), and pinned to the bottom of the screen a page claim + contact (phone, e-mail, address, CTA). Mobile: chip bar under the header.
  - Per service: audience label above the title; middle = claim, intro text, "Jak probíhá" as numbered steps (bold step name on its own line), note, "Doplnit" todo; right = "Pro koho" and "Co získáte" boxes + small "Domluvit konzultaci" text link (preselects form topic). Under 1180px the right column goes under the text.
  - Pro firmy: page intro in two columns full content width; logo strip under it ("Reprezentativní výběr společností, se kterými jsem spolupracoval"), small grey logos with names under them, colour + blue name on hover, 2 rows on wide screens.
- `/o-mne` (new): O mně text with a smaller portrait (180px) next to the heading, logo strip (nav label "Reference"), contact section with the form. All CTAs go to `/o-mne?tema=...#kontakt`.
- Kept as is: texts, colours, fonts, site.js behaviour (menu, todo notes on non-www hosts, form via Web3Forms), 404, _redirects.

## Approaches for shared blocks (Martin picked A)

| | How | Trade-off |
|---|---|---|
| **A: build script (picked)** | `src/` pages with `<!-- include name -->`, `partials/*.html`; `python3 build.py` writes `public/`; Pages runs it on push | plain static HTML out; owner can no longer upload finished HTML via GitHub web (site is edited mostly via LLMs) |
| B: Pages Function + HTMLRewriter | inject partials per request | Worker call per view, more moving parts |
| C: copy-paste | as today | drift |
| D: client-side fetch | | worse SEO, flash; rejected |

## Build

- `build.py`: stdlib only. Copies everything from `src/` to `public/`, in `*.html` replaces `<!-- include NAME -->` with `partials/NAME.html` (one level, fail on a missing partial). Marks the current nav link with `aria-current="page"` by matching the page path.
- Pages project settings: build command `python3 build.py`, output directory `public`. Changing them affects production: done by Martin or with his explicit OK at deploy time.
- Side effect: repo root (AGENTS.md, docs/) stops being publicly served.
- Typography: the build glues every word of 1-3 letters to the next word with `&nbsp;` (Czech rule against short words at line end, Martin wants ≤3 chars). Only text nodes; skips tags/attributes, `<head>`, `<script>`, `<style>`, `<textarea>`, `<pre>`.
- Local: `python3 build.py && wrangler pages dev public`.
- `.gitignore`: `public/`, `.wrangler/`.

## SEO bits

- New `/o-mne`: title, description, canonical, og (reuse og-image.jpg), JSON-LD (ProfilePage + Person, breadcrumb). Add to sitemap, bump lastmod on changed pages.
- Homepage JSON-LD stays (ProfessionalService + Person + offers incl. Osobní koučink).
- Logos move to `img/logos/` (sources in `img/logos/SOURCES.md` stays out of `public/`).

## Open / for Vladimír

- Consent to show client logos; better files for Tenza (98x48 PNG only), innogy (old brand), Teva (old), KÚ-MSK (coat of arms).
- Sidebar claim for /pro-jednotlivce is Claude's text, needs his.
- og-pro-jednotlivce.jpg text may still say only "poradenství".

## Left to the builder

- Exact partial split (header, footer, sidebar-contact, logos, cta-band), CSS merge of draft.css into style.css, deleting `/draft`.
