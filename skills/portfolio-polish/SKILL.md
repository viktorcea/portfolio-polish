---
name: portfolio-polish
description: Audit and polish design portfolios and case studies for search metadata, sharing cards, readable initial HTML, and rendered accessibility. Use for portfolio SEO and GEO reviews or release checks where the existing design must be preserved.
license: MIT
---

# Portfolio Polish

Identify the routes in scope, their publication state, and the content source. Read the project’s instructions. Start with the actual HTTP response, then review the rendered page. Keep preview and production findings tied to the URLs tested.

## Inspect the first response

- Run `python3 scripts/check_html.py URL --expect "phrase from the case study" --check-share-images` from this skill’s folder. The checker reports one page. The image flag makes requests to the declared sharing images. Confirm the fetch scope before using it on pages with third-party assets.
- Check the status and final URL, title, description, canonical, and Open Graph tags. Review X tags where the project supplies them. Compare routes for reused titles or descriptions. Open the share image and inspect its crop at thumbnail size.
- Confirm that the initial response contains the visible story. Look for the author or role, problem, decisions, and outcomes. Tie claims to evidence and distinguish prototype findings from production results. Use structured data where it accurately describes visible content.
- For a site-wide release, compare the sitemap to the canonical published routes. Check representative internal links, redirects, `robots.txt`, and a missing URL. Review search crawler access and training permissions as separate decisions.

## Refine the copy and check the design

- Lead titles with the project or reader’s question. Write a unique description with the person’s contribution and one concrete decision, constraint, or outcome. Keep the main point early. Google may generate a different [title link](https://developers.google.com/search/docs/appearance/title-link) or [snippet](https://developers.google.com/search/docs/appearance/snippet).
- Compare the search copy with the [Open Graph](https://ogp.me/) copy. Use a share-specific title or description when needed for context. Review the actual card on the intended sharing surface when available.
- Review headings, alt text, image dimensions, native links, tab order, visible focus, and contrast. Keep the authored typography, layouts, theme tokens, and artwork framing. If a change touches media or loading, compare the crop, rendered size, and bytes before and after.
- When adding readable initial HTML, render from the same source as the interactive article. Check reading with JavaScript disabled, then enable it and verify theme and layout controls and interactive figures.

Report the observed evidence and the smallest useful fix for each finding. Make changes within the requested scope and verify them on the built routes.
