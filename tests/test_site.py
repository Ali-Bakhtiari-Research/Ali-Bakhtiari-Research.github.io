"""Structural checks for the static portfolio site.

Run with:  /usr/bin/python3 -m unittest discover -s tests -v
"""

import os
import re
import struct
import unittest
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

INDEX = "index.html"

PROJECTS = {
    "projects/karun-4-reservoir.html": {
        "image": "assets/projects/karun-4-reservoir.jpg",
        "keyword": "Karun",
    },
    "projects/caspian-coastline.html": {
        "image": "assets/projects/caspian-coastline.webp",
        "keyword": "Caspian",
    },
    "projects/runoff-uncertainty.html": {
        "image": "assets/projects/runoff-uncertainty.jpg",
        "keyword": "Uncertainty",
    },
    "projects/watershed-1-management.html": {
        "image": "assets/projects/watershed-1-management.jpg",
        "keyword": "Watershed",
    },
}

PAGES = [INDEX] + list(PROJECTS)

VOID = {
    "area", "base", "br", "col", "embed", "hr", "img", "input", "link",
    "meta", "param", "source", "track", "wbr",
}


def read(rel_path):
    with open(os.path.join(ROOT, rel_path), encoding="utf-8") as handle:
        return handle.read()


def soup(rel_path):
    return BeautifulSoup(read(rel_path), "html.parser")


class TagBalanceChecker(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.errors = []

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        self.stack.append((tag, self.getpos()))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack:
            self.errors.append(f"stray </{tag}> at {self.getpos()}")
            return
        open_tag, pos = self.stack.pop()
        if open_tag != tag:
            self.errors.append(
                f"</{tag}> at {self.getpos()} closes <{open_tag}> opened at {pos}"
            )


def local_target(page, url):
    """Map a local src/href to a root-relative path, or None if external."""
    parts = urlsplit(url)
    if parts.scheme or parts.netloc or url.startswith(("#", "mailto:", "tel:", "data:", "javascript:")):
        return None
    path = unquote(parts.path)
    if not path:
        return page
    if path.startswith("/"):
        return path.lstrip("/") or INDEX
    return os.path.normpath(os.path.join(os.path.dirname(page), path)).replace(os.sep, "/")


class PageBuildTests(unittest.TestCase):
    def test_all_pages_exist(self):
        for page in PAGES:
            self.assertTrue(os.path.isfile(os.path.join(ROOT, page)), f"missing {page}")

    def test_pages_are_balanced_html(self):
        for page in PAGES:
            checker = TagBalanceChecker()
            checker.feed(read(page))
            checker.close()
            self.assertEqual(checker.errors, [], f"{page}: {checker.errors}")
            self.assertEqual(checker.stack, [], f"{page}: unclosed {checker.stack}")

    def test_pages_have_required_head(self):
        for page in PAGES:
            page_soup = soup(page)
            self.assertEqual(page_soup.html.get("lang"), "en", f"{page}: lang")
            self.assertTrue(page_soup.title and page_soup.title.text.strip(), f"{page}: title")
            self.assertTrue(page_soup.find("meta", attrs={"name": "description"}), f"{page}: description")
            self.assertTrue(page_soup.find("meta", attrs={"name": "viewport"}), f"{page}: viewport")
            self.assertEqual(len(page_soup.find_all("h1")), 1, f"{page}: exactly one h1")

    def test_no_duplicate_ids(self):
        for page in PAGES:
            ids = [node["id"] for node in soup(page).find_all(id=True)]
            self.assertEqual(len(ids), len(set(ids)), f"{page}: duplicate ids {ids}")

    def test_local_links_resolve(self):
        for page in PAGES:
            page_soup = soup(page)
            for node in page_soup.find_all(["a", "link", "img", "script", "source"]):
                url = node.get("href") or node.get("src")
                if not url:
                    continue
                target = local_target(page, url)
                if target is None:
                    continue
                full = os.path.join(ROOT, target)
                self.assertTrue(os.path.isfile(full), f"{page}: broken link {url}")
                fragment = urlsplit(url).fragment
                if fragment and target.endswith(".html"):
                    self.assertTrue(
                        soup(target).find(id=fragment),
                        f"{page}: anchor #{fragment} not found in {target}",
                    )

    def test_images_are_real(self):
        for page in PAGES:
            for img in soup(page).find_all("img"):
                src = img.get("src")
                target = local_target(page, src)
                self.assertTrue(target, f"{page}: img without local src")
                self.assertTrue(img.get("alt"), f"{page}: img {src} missing alt")
                size = os.path.getsize(os.path.join(ROOT, target))
                self.assertGreater(size, 1024, f"{page}: img {src} suspiciously small")

    def test_favicon_uses_new_logo(self):
        page_soup = soup(INDEX)
        icons = page_soup.find_all("link", rel=lambda value: value and "icon" in value)
        self.assertTrue(icons, "no favicon link")
        sources = [link.get("href") for link in icons]
        self.assertIn("assets/favicon.png", sources)
        for src in sources:
            self.assertTrue(os.path.isfile(os.path.join(ROOT, src)), f"missing {src}")

    def test_favicon_is_square_png(self):
        with open(os.path.join(ROOT, "assets/favicon.png"), "rb") as handle:
            header = handle.read(33)
        self.assertEqual(header[:8], b"\x89PNG\r\n\x1a\n", "favicon must be PNG")
        width, height = struct.unpack(">II", header[16:24])
        self.assertEqual(width, height, "favicon must be square")
        self.assertLessEqual(max(width, height), 512)


class IndexPageTests(unittest.TestCase):
    def setUp(self):
        self.doc = soup(INDEX)

    def test_banner_is_first_block_in_main(self):
        main = self.doc.find("main")
        sections = [node for node in main.find_all("section", recursive=False)]
        self.assertTrue(sections, "main has no sections")
        first = sections[0]
        self.assertIn("banner", first.get("class", []), "first section must be the banner")
        banner_img = first.find("img")
        self.assertTrue(banner_img, "banner has no image")
        self.assertIn("assets/banner-me", banner_img["src"])
        # The illustration must be the banner's own figure, styled large by CSS.
        self.assertIsNotNone(
            banner_img.find_parent("figure", class_="banner-art"),
            "banner image must sit inside the banner-art figure",
        )

    def test_profile_photo_on_index(self):
        sources = [img["src"] for img in self.doc.find_all("img")]
        self.assertTrue(any("assets/profile" in src for src in sources), sources)

    def test_projects_section_lists_every_project(self):
        section = self.doc.find(id="projects")
        self.assertTrue(section, "missing #projects section")
        cards = section.find_all("article")
        self.assertEqual(len(cards), 4, "expected four project cards")
        for card in cards:
            link = card.find("a", href=True)
            self.assertTrue(link, "project card needs a link")
            target = local_target(INDEX, link["href"])
            self.assertIn(target, PROJECTS, f"unexpected project link {link['href']}")
            self.assertTrue(card.find("img"), "project card needs a thumbnail")
            summary = card.select_one(".project-card-body p:not(.project-kicker)")
            self.assertTrue(summary, "project card needs a summary paragraph")
            self.assertGreater(
                len(summary.get_text(strip=True)), 120, "summary too short"
            )

    def test_nav_links_to_projects(self):
        nav = self.doc.find("nav", id="site-nav")
        self.assertTrue(nav)
        self.assertTrue(nav.find("a", href="#projects"))


class ProjectPageTests(unittest.TestCase):
    def test_project_pages_have_expected_structure(self):
        for page, meta in PROJECTS.items():
            page_soup = soup(page)
            title = page_soup.title.text
            self.assertIn(meta["keyword"], title, f"{page}: title mentions project")
            self.assertTrue(
                any(meta["image"].split("/")[-1] in (img.get("src") or "")
                    for img in page_soup.find_all("img")),
                f"{page}: uses its own image",
            )
            self.assertTrue(page_soup.find("link", href="../style.css"), f"{page}: shared css")
            self.assertTrue(page_soup.find("script", src="../script.js"), f"{page}: shared js")
            self.assertTrue(
                page_soup.find("link", rel=lambda value: value and "icon" in value),
                f"{page}: favicon",
            )
            back = [a.get("href") for a in page_soup.find_all("a", href=True)]
            self.assertTrue(any("../index.html" in (href or "") for href in back), f"{page}: back link")
            # Project pages should carry real narrative sections, not a stub.
            text = page_soup.find("main").get_text(" ", strip=True)
            self.assertGreater(len(text), 1200, f"{page}: page is too thin ({len(text)} chars)")

    def test_project_pages_cross_link(self):
        targets = list(PROJECTS)
        for page in targets:
            page_soup = soup(page)
            hrefs = [local_target(page, a["href"]) for a in page_soup.find_all("a", href=True)]
            others = [t for t in targets if t != page]
            self.assertTrue(any(o in hrefs for o in others), f"{page}: no link to another project")

    def test_project_meta_description(self):
        for page in PROJECTS:
            desc = soup(page).find("meta", attrs={"name": "description"})["content"]
            self.assertGreater(len(desc.strip()), 60, f"{page}: thin description")


if __name__ == "__main__":
    unittest.main()
