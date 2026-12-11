#!/usr/bin/env python3
"""Inspect metadata and readable article content in the initial HTTP response."""

import argparse
import json
from html.parser import HTMLParser
from urllib.error import HTTPError
from urllib.parse import unquote, urljoin, urlsplit
from urllib.request import Request, urlopen


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.headings = []
        self.meta = {}
        self.links = []
        self.images = []
        self.ids = set()
        self.title = ""
        self.h1_text = []
        self.canonical = ""
        self.article = []
        self.in_title = False
        self.in_body = False
        self.in_h1 = False
        self.article_depth = 0
        self.main_depth = 0
        self.main = []
        self.ignored_depth = 0

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag in ("script", "style", "template"):
            self.ignored_depth += 1
        if self.ignored_depth:
            return
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if tag == "body":
            self.in_body = True
        elif tag == "title" and not self.in_body:
            self.in_title = True
        elif tag == "article":
            self.article_depth += 1
        elif tag == "main":
            self.main_depth += 1
        elif tag == "meta" and not self.in_body:
            name = attrs.get("property") or attrs.get("name")
            if name:
                self.meta.setdefault(name, []).append(attrs.get("content") or "")
        elif tag == "link" and not self.in_body and "canonical" in (attrs.get("rel") or "").split():
            self.canonical = attrs.get("href", "")
        elif tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])
        elif tag == "img":
            self.images.append(attrs)
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.headings.append(int(tag[1]))
            if tag == "h1":
                self.in_h1 = True
                self.h1_text.append("")

    def handle_endtag(self, tag):
        if self.ignored_depth:
            if tag in ("script", "style", "template"):
                self.ignored_depth -= 1
            return
        if tag == "title":
            self.in_title = False
        elif tag == "h1":
            self.in_h1 = False
        elif tag == "article":
            self.article_depth = max(0, self.article_depth - 1)
        elif tag == "main":
            self.main_depth = max(0, self.main_depth - 1)

    def handle_data(self, data):
        if self.ignored_depth:
            return
        if self.in_title:
            self.title += data
        if self.in_h1:
            self.h1_text[-1] += data
        if self.article_depth:
            self.article.append(data)
        if self.main_depth:
            self.main.append(data)


def inspect_image(url):
    try:
        parts = urlsplit(url)
        if parts.scheme not in ("https", "http") or not parts.hostname:
            return {"url": url, "is_image": False, "error": "Expected an HTTP or HTTPS image URL"}
        with urlopen(Request(url, headers={"Accept": "image/*"}), timeout=10) as response:
            content_type = response.headers.get_content_type()
            return {
                "url": response.url,
                "status": response.status,
                "content_type": content_type,
                "is_image": response.status == 200 and content_type.startswith("image/"),
            }
    except HTTPError as error:
        return {"url": error.url, "status": error.code, "is_image": False}
    except (OSError, ValueError) as error:
        return {"url": url, "is_image": False, "error": str(error)}


def inspect(url, expected_phrases, check_share_images=False):
    with urlopen(Request(url, headers={"Accept": "text/html"}), timeout=20) as response:
        status = response.status
        final_url = response.url
        page = Page()
        page.feed(response.read().decode(response.headers.get_content_charset() or "utf-8"))

    required = ("description", "og:type", "og:title", "og:description", "og:image", "og:url")
    additional = ("robots", "og:image:alt", "twitter:card", "twitter:title",
                  "twitter:description", "twitter:image")
    article = " ".join(" ".join(page.article).split())
    main = " ".join(" ".join(page.main).split())
    reading_text = article or main
    title = page.title.strip()
    copy_fields = ("description", "og:title", "og:description", "twitter:title", "twitter:description")
    image_checks = {}
    if check_share_images:
        for name in ("og:image", "twitter:image"):
            candidates = page.meta.get(name, [])
            if candidates and candidates[0].strip():
                target = urljoin(final_url, candidates[0].strip())
                if target not in image_checks:
                    image_checks[target] = inspect_image(target)

    return {
        "requested_url": url,
        "url": final_url,
        "redirected": final_url != url,
        "status": status,
        "title": title,
        "copy_character_counts": {
            "title": len(title),
            **{name: [len(value.strip()) for value in page.meta.get(name, [])] for name in copy_fields},
        },
        "canonical": page.canonical,
        "metadata": {name: page.meta.get(name, []) for name in required + additional},
        "sharing_image_checks": list(image_checks.values()) if check_share_images else None,
        "missing_or_duplicate_metadata": [
            name for name in required
            if not page.meta.get(name) or not page.meta[name][0].strip()
            or (name != "og:image" and len(page.meta[name]) != 1)
        ],
        "initial_h1_count": page.headings.count(1),
        "initial_h1_text": [" ".join(heading.split()) for heading in page.h1_text],
        "heading_jumps": [
            [previous, current]
            for previous, current in zip(page.headings, page.headings[1:])
            if current > previous + 1
        ],
        "article_word_count": len(article.split()),
        "main_word_count": len(main.split()),
        "missing_expected_text": [
            phrase for phrase in expected_phrases if " ".join(phrase.split()) not in reading_text
        ],
        "images_missing_alt": [image.get("src") for image in page.images if "alt" not in image],
        "images_missing_dimensions": [
            image.get("src") for image in page.images if not (image.get("width") and image.get("height"))
        ],
        "missing_fragment_targets": sorted({
            href for href in page.links
            if href not in ("#top", "#") and href.startswith("#") and unquote(href[1:]) not in page.ids
        }),
        "internal_links": sorted({
            urljoin(final_url, href) for href in page.links
            if urlsplit(urljoin(final_url, href)).netloc == urlsplit(final_url).netloc
        }),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("--expect", action="append", default=[], help="Expected article or main text")
    parser.add_argument("--check-share-images", action="store_true", help="Fetch declared Open Graph and X images")
    args = parser.parse_args()
    try:
        parts = urlsplit(args.url)
        if parts.scheme not in ("https", "http") or not parts.hostname:
            parser.error("URL must use HTTP or HTTPS")
        report = inspect(args.url, args.expect, args.check_share_images)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Could not inspect {args.url}: {error}\n")
    print(json.dumps(report, indent=2, ensure_ascii=False))
