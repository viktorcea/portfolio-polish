# Portfolio Polish

A Codex skill for checking what a design portfolio sends to search engines, share previews, and readers. It pairs a first-response HTML check with a visual review so the audit can improve discovery while preserving the typography, layout, and art direction.

- [Skill](skills/portfolio-polish/SKILL.md) covers titles and descriptions, sharing cards, crawler-readable stories, and rendered accessibility.
- [HTML checker](skills/portfolio-polish/scripts/check_html.py) uses Python’s standard library to inspect a single HTTP URL. It reports metadata, headings, readable content, image attributes, and local fragment links. It can make a second request to verify the status and media type of declared share images.
- [Demo portfolio](demo/) is a fictional local site with two versions of the same case study. It uses static files and includes a sitemap and an original sample cover.

## Try the demo

Clone this repo and run the following from its root.

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory demo
```

Open [the demo homepage](http://127.0.0.1:8000/) and compare **Before the audit** with **Ready for review**. Both show the same story in a normal browser. In another terminal, inspect the actual responses.

```sh
python3 skills/portfolio-polish/scripts/check_html.py \
  http://127.0.0.1:8000/before.html \
  --expect "The revised trip detail surfaced the next departure" \
  --check-share-images

python3 skills/portfolio-polish/scripts/check_html.py \
  http://127.0.0.1:8000/case-study.html \
  --expect "The revised trip detail surfaced the next departure" \
  --check-share-images
```

The before page reports missing descriptions, a share-image 404, and the missing phrase. The ready page reports readable article text and an image response. The checker returns JSON for either page. An unsuccessful page request exits with an error. Findings inside a successful report are evidence for the review.

## Use the skill on a project

Give Codex the [skill file](skills/portfolio-polish/SKILL.md) and tell it which routes to review. Keep the `scripts` directory alongside the skill so it can run the checker.

> Use Portfolio Polish to review my homepage and two case studies. Show what is in the first response, compare the sharing cards, then report the smallest fixes that preserve the design.

The checker reads the initial response. Use the rendered browser review to judge crops, keyboard interactions, and contrast. The demo’s metadata uses loopback URLs for local testing.

## References

The workflow was informed by [codex-seo](https://github.com/kylewhirl/codex-seo), [Agentic SEO Skill](https://github.com/Bhanunamikaze/Agentic-SEO-Skill), [geoskills](https://github.com/Cognitic-Labs/geoskills), [Google Search Central](https://developers.google.com/search/docs), and the [Open Graph protocol](https://ogp.me/).

Released under the [MIT license](LICENSE).
