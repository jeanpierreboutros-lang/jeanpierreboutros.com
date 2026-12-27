#!/usr/bin/env python3
"""Dependency-free checks for the static URL inventory, metadata and graph.

Optional --vocabulary PATH checks types, properties, domains and ranges against
the official Schema.org JSON-LD vocabulary, without a network call during tests.
"""
import argparse
from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from hashlib import sha256
from urllib.parse import unquote, urlsplit
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree as ET
from seo_content import CASE_STUDIES, PRODUCTS, PROJECT_METADATA

ROOT = Path(__file__).resolve().parent
SITE = "https://www.jeanpierreboutros.com"


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.refs = []
        self.meta = {}
        self.canonical = []
        self.titles = []
        self.h1 = 0
        self.json = []
        self.labels = []
        self.cards = []
        self.dialogs = []
        self.gallery_links = []
        self.images = []
        self.downloads = []
        self.mode = None
        self.buffer = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        self.labels.extend(a.get("aria-labelledby", "").split())
        self.labels.extend(a.get("aria-controls", "").split())
        if tag == "meta":
            self.meta[a.get("name", a.get("property"))] = a.get("content", "")
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical.append(a["href"])
        if tag == "h1":
            self.h1 += 1
        for attr in ("href", "src"):
            if a.get(attr):
                self.refs.append(a[attr])
        if "srcset" in a:
            self.refs.extend(part.strip().split()[0] for part in a["srcset"].split(","))
        if tag == "img" and "src" in a:
            self.images.append(a)
        if "download" in a:
            self.downloads.append(a["href"])
        if "data-project-card" in a:
            self.cards.append(a)
        if "data-project-dialog" in a:
            self.dialogs.append(a)
        if "data-gallery-index" in a:
            self.gallery_links.append(a)
        if tag == "title":
            self.mode, self.buffer = "title", []
        if tag == "script" and a.get("type") in ("application/ld+json", "application/json"):
            self.mode, self.buffer = a["type"], []

    def handle_data(self, data):
        if self.mode:
            self.buffer.append(data)

    def handle_endtag(self, tag):
        if tag not in ("title", "script") or not self.mode:
            return
        value = "".join(self.buffer)
        if self.mode == "title":
            self.titles.append(value)
        elif self.mode == "application/ld+json":
            self.json.append(json.loads(value))
        self.mode, self.buffer = None, []


def local_target(ref, source):
    url = urlsplit(ref)
    if url.scheme and (url.scheme != "https" or url.netloc not in
                       ("www.jeanpierreboutros.com", "jeanpierreboutros.com")):
        return None
    if url.netloc and url.netloc not in ("www.jeanpierreboutros.com", "jeanpierreboutros.com"):
        return None
    path = unquote(url.path)
    target = (ROOT / path.lstrip("/")) if path.startswith("/") else source.parent / path
    if not path:
        target = source
    if target.is_dir():
        target = target / "index.html"
    return target, unquote(url.fragment)


def vocabulary_check(documents, path):
    vocabulary = json.loads(Path(path).read_text())
    def name(value):
        return value.replace("https://schema.org/", "").replace("http://schema.org/", "").replace("schema:", "")
    definitions = {name(item["@id"]): item for item in vocabulary["@graph"]}
    def values(value):
        return value if isinstance(value, list) else [value]
    def ids(value):
        return [name(v["@id"]) for v in values(value) if isinstance(v, dict) and "@id" in v]
    def ancestors(kind, visited=None):
        visited = set() if visited is None else visited
        if kind in visited:
            return visited
        visited.add(kind)
        for parent in ids(definitions.get(kind, {}).get("rdfs:subClassOf", [])):
            ancestors(parent, visited)
        return visited
    count = 0
    for document in documents:
        entities = {item["@id"]: item for item in document["@graph"] if "@id" in item}
        def inspect(node):
            nonlocal count
            if not isinstance(node, dict):
                return
            types = values(node.get("@type", []))
            inherited = set().union(*(ancestors(kind) for kind in types)) if types else set()
            for kind in types:
                assert kind in definitions, f"Unknown Schema.org type: {kind}"
            for prop, value in node.items():
                if prop.startswith("@"):
                    continue
                assert prop in definitions, f"Unknown Schema.org property: {prop}"
                definition = definitions[prop]
                domains = set(ids(definition.get("schema:domainIncludes", [])))
                assert not domains or not inherited or domains & inherited, (types, prop, "domain")
                ranges = set(ids(definition.get("schema:rangeIncludes", [])))
                for item in values(value):
                    if isinstance(item, dict):
                        target = entities.get(item.get("@id"), item)
                        item_types = values(target.get("@type", []))
                        item_ancestors = set().union(*(ancestors(t) for t in item_types)) if item_types else set()
                        assert not ranges or not item_ancestors or ranges & item_ancestors, (types, prop, item_types, "range")
                        inspect(item)
                    elif isinstance(item, bool):
                        assert not ranges or "Boolean" in ranges, (prop, "boolean")
                    elif isinstance(item, (int, float)):
                        assert not ranges or ranges & {"Integer", "Number", "Float"}, (prop, "number")
                    elif isinstance(item, str):
                        assert not ranges or ranges & {"Text", "URL", "Date", "DateTime", "Time", "Duration"}, (prop, ranges, "text")
                count += 1
        for node in document["@graph"]:
            inspect(node)
    return count


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--vocabulary")
    args = parser.parse_args()
    tree = ET.parse(ROOT / "sitemap.xml")
    entries = tree.findall("{*}url")
    urls = [entry.findtext("{*}loc") for entry in entries]
    assert len(urls) == len(set(urls)) == 62, "Expected 62 unique canonical pages"
    inventory = {ROOT / url.removeprefix(SITE).strip("/") / "index.html" for url in urls}
    assert inventory == set(ROOT.rglob("index.html")), "Sitemap must cover every generated HTML page"
    pages = {}
    for url in urls:
        assert url.startswith(SITE + "/") and url.endswith("/") and "?" not in url
        path = ROOT / url.removeprefix(SITE).strip("/") / "index.html"
        assert path.is_file(), path
        text = path.read_text()
        page = Page(text)
        assert page.canonical == [url], (path, "canonical")
        assert page.h1 == 1, (path, "H1")
        assert len(page.titles) == 1 and page.titles[0].strip(), (path, "title")
        assert page.meta.get("description", "").strip(), (path, "description")
        assert 20 <= len(page.titles[0]) <= 65, (path, "Editorial title length")
        assert 100 <= len(page.meta["description"]) <= 165, (path, "Editorial description length")
        assert "noindex" not in page.meta.get("robots", ""), path
        assert page.meta.get("ga-measurement-id") == "G-KHS391KEP1", (path, "Analytics stream")
        assert 'src="https://www.googletagmanager.com/' not in text, (path, "Tag loaded before consent")
        assert "privacy-details" in page.ids and "analytics-choice-title" in page.ids
        analytics_version = sha256((ROOT / "analytics.js").read_bytes()).hexdigest()[:12]
        assert f'/analytics.js?v={analytics_version}' in page.refs, (path, "Analytics asset")
        assert page.meta["og:url"] == url and page.meta["og:title"] == page.titles[0]
        assert page.meta["twitter:title"] == page.titles[0]
        assert page.meta["og:description"] == page.meta["twitter:description"] == page.meta["description"]
        assert page.meta["og:image"] == page.meta["twitter:image"]
        assert page.meta["og:image:type"] == "image/webp"
        social_image = local_target(page.meta["og:image"], path)[0]
        manifest = json.loads((ROOT / "photos/optimized/manifest.json").read_text())
        variant = next(v for info in manifest.values() for v in info["variants"]
                       if ROOT / v["src"] == social_image)
        assert (page.meta["og:image:width"], page.meta["og:image:height"]) == (str(variant["width"]), str(variant["height"]))
        webpage = next(item for item in page.json[0]["@graph"]
                       if item.get("@id") == url + "#webpage")
        assert webpage["dateModified"] == next(entry.findtext("{*}lastmod") for entry in entries if entry.findtext("{*}loc") == url)
        if url.startswith(SITE + "/projects/") and url != SITE + "/projects/":
            assert page.meta["og:type"] == "article"
            record = next(item for item in page.json[0]["@graph"] if item.get("@type") == "Article")
            assert record["author"]["@id"] == SITE + "/#person"
            assert record["mainEntityOfPage"]["@id"] == url + "#webpage"
            if "/studio-jpb/" not in url and "/studio-integration/" not in url:
                assert re.fullmatch(r"\d{4}(?:-\d{2}(?:-\d{2})?)?", record["temporalCoverage"])
        assert len(page.ids) == len(set(page.ids)), (path, "duplicate IDs")
        assert all(label in page.ids for label in page.labels), (path, "ARIA reference")
        assert all(all(k in img for k in ("alt", "width", "height")) for img in page.images)
        assert len(page.json) == 1 and page.json[0].get("@graph"), (path, "JSON-LD")
        identity = next(item for item in page.json[0]["@graph"] if item.get("@type") == "Person")
        assert identity["@id"] == SITE + "/#person" and identity["name"] == "Jean-Pierre Boutros"
        assert len(identity["sameAs"]) == 4 and len(set(identity["sameAs"])) == 4
        assert "Audio software development" in identity["knowsAbout"]
        if url != SITE + "/":
            breadcrumb = next(n for n in page.json[0]["@graph"] if n.get("@type") == "BreadcrumbList")
            items = breadcrumb["itemListElement"]
            assert [i["position"] for i in items] == list(range(1, len(items) + 1))
            assert items[-1]["item"]["@id"] == url
        if url == SITE + "/audio-software-developer/":
            applications = [n for n in page.json[0]["@graph"] if n.get("@type") == "SoftwareApplication"]
            assert {n["name"] for n in applications} == {p[2] for p in PRODUCTS}
            assert all(p[0] in page.ids for p in PRODUCTS)
            assert all("offers" not in n and "aggregateRating" not in n for n in applications)
        if url.startswith(SITE + "/projects/") and url != SITE + "/projects/":
            slug = url.removeprefix(SITE + "/projects/").strip("/")
            assert (page.titles[0], page.meta["description"]) == PROJECT_METADATA[slug]
            if slug in CASE_STUDIES:
                assert CASE_STUDIES[slug][0] in text
        pages[path] = page
        for ref in page.refs + [page.meta["og:image"], page.meta["twitter:image"]]:
            target = local_target(ref, path)
            if target:
                assert target[0].is_file(), (path, ref, "missing local target")
    assert len({page.titles[0] for page in pages.values()}) == len(urls), "Duplicate titles"
    assert len({page.meta["description"] for page in pages.values()}) == len(urls), "Duplicate descriptions"
    incoming = Counter()
    for source, page in pages.items():
        for ref in page.refs:
            target = local_target(ref, source)
            if not target or target[0] not in pages:
                continue
            assert not target[1] or target[1] in pages[target[0]].ids, (source, ref, "fragment")
            if target[0] != source:
                incoming[target[0]] += 1
    assert all(incoming[path] for path in pages if path != ROOT / "index.html"), "Orphan page"
    home = pages[ROOT / "index.html"]
    assert len(home.cards) == len(home.dialogs) == 50
    assert sum("data-featured" in card for card in home.cards) == 6
    assert Counter(card["data-category"] for card in home.cards) == {"foh": 30, "monitors": 14, "broadcast": 1, "studio": 3, "technical": 2}
    home_text = (ROOT / "index.html").read_text()
    project_dates = re.findall(r'<time class="portfolio-date" datetime="([^"]+)">', home_text)
    assert len(project_dates) == 48 and project_dates == sorted(project_dates, reverse=True), "Project date order"
    years = re.findall(r'data-project-year-group="([^"]+)"', home_text)
    assert years == list(dict.fromkeys(d[:4] for d in project_dates)) + ["ongoing"], "Project year groups"
    assert all(card["data-project-year"] == "ongoing" for card in home.cards[-2:]), "Ongoing studio practices"
    assert [card["data-project-card"] for card in home.cards[:2]] == ["boudchart-beirut-hall-2026", "marwan-khoury-casino-du-liban-2026"], "December concerts lead the chronology"
    for slug, event_date in (("boudchart-beirut-hall-2026", "2026-12-26"), ("marwan-khoury-casino-du-liban-2026", "2026-12-18")):
        event_text = (ROOT / "projects" / slug / "index.html").read_text()
        assert f'"temporalCoverage":"{event_date}"' in event_text, (slug, "Production date")
        assert "Event artwork" in event_text and "Beiruting" in event_text, (slug, "Accurate image label and attribution")
        assert f"/projects/{slug}/" in (ROOT / "live-sound-engineer/index.html").read_text(), (slug, "Service link")
    ry_x = (ROOT / "projects/ry-x-qatar-philharmonic-doha/index.html").read_text()
    assert all(value in ry_x for value in ("RY X", "Qatar Philharmonic Orchestra", "FOH engineer", "23 November 2026", "Auditorium 3", "QNCC", "Doha Film Festival")), "RY X role, orchestra, venue, festival and date"
    assert "2026-11-23" in project_dates and '"temporalCoverage":"2026-11-23"' in ry_x, "RY X production date"
    for related in ("live-sound-engineer", "orchestra-sound-engineer", "international-projects"):
        assert "/projects/ry-x-qatar-philharmonic-doha/" in (ROOT / related / "index.html").read_text(), (related, "RY X project link")
    tarteeb = (ROOT / "projects/tarteeb-shareet-doha/index.html").read_text()
    assert all(value in tarteeb for value in ("FOH engineer", "14 November 2026", "Al Mayassa Theatre", "QNCC", "Tarteeb")), "Tarteeb role, venue and date"
    assert "2026-11-14" in project_dates, "Tarteeb date in chronology"
    assert len(re.findall(r'<h4>.*?</h4>', home_text)) >= 50, "Project headings nested under year headings"
    for slug, works in {
        "recording-engineer": ("Warana Eh", "Nour", "Mech Rah Khallik Tfell"),
        "mixing-mastering": ("Men Nazra", "Noss Omry", "Golden Album"),
    }.items():
        service_text = (ROOT / slug / "index.html").read_text()
        assert all(work in service_text for work in works), (slug, "Named studio experience")
        assert service_text.count('<details>') == 4, (slug, "Visible FAQs")
    gallery = json.loads(re.search(r'id="gallery-data">(.*?)</script>', (ROOT / "index.html").read_text(), re.S)[1])
    assert len(gallery) == 40
    assert len(home.gallery_links) >= 40
    assert len({photo["src"] for photo in gallery}) == 40
    assert all(photo["alt"].strip() and photo["caption"].strip() for photo in gallery)
    assert all("RY X" in photo["caption"] for photo in gallery[-4:])
    assert all(link["href"] == gallery[int(link["data-gallery-index"])]["src"] for link in home.gallery_links)
    assert len(home.downloads) == 3 and len(set(home.downloads)) == 1
    for slug, role in {
        "marwan-khoury-casino-du-liban-2026": "Monitor engineer for Marwan Khoury",
        "boudchart-beirut-hall-2026": "FOH engineer",
        "baligh-hamdi-night": "Monitor engineer for Nancy Ajram",
        "warda-night": "Monitor engineer for Nancy Ajram",
        "night-of-arab-stars": "Monitor engineer for Nancy Ajram",
        "nancy-ajram-expo-dubai": "Monitor engineer for Nancy Ajram",
        "ehdeniyat-adam": "Monitor engineer for Adam",
        "nancy-ajram-olympia": "FOH engineer",
        "ehdeniyat-abeer-nehme": "FOH engineer",
        "ehdeniyat-al-shami": "FOH engineer",
        "marcel-khalife-amman": "Monitor &amp; recording engineer",
        "abeer-nehme-baalbeck": "FOH engineer",
        "beiteddine-marco-polo": "Audio technical supervision",
        "carole-samaha-golden-album": "Mixing &amp; mastering engineer",
        "zade-dirani-dbayeh": "FOH engineer",
        "zade-dirani-amman": "FOH engineer",
        "marcel-khalife-baalbeck": "FOH engineer",
        "nancy-ajram-jounieh": "FOH engineer",
        "mazeej-ndu": "FOH engineer",
        "beirut-the-sea-lover": "3D sound mixing",
    }.items():
        assert role in (ROOT / "projects" / slug / "index.html").read_text(), (slug, role)
    robots = RobotFileParser()
    robots.parse((ROOT / "robots.txt").read_text().splitlines())
    for bot in ("Googlebot", "bingbot", "OAI-SearchBot", "Claude-SearchBot",
                "PerplexityBot", "ChatGPT-User", "Claude-User", "Perplexity-User"):
        assert all(robots.can_fetch(bot, url) for url in urls), bot
    assert not robots.can_fetch("GPTBot", SITE + "/"), "Owner's training exclusion"
    assert robots.site_maps() == [SITE + "/sitemap.xml"]
    assert "class=\"selected-credits" not in (ROOT / "index.html").read_text()
    if args.vocabulary:
        checked = vocabulary_check([p.json[0] for p in pages.values()], args.vocabulary)
        print(f"PASS: {checked} Schema.org property/domain/range checks against official vocabulary")
    print("PASS: 62 pages; complete sitemap; unique concise metadata/H1s; canonicals and breadcrumbs; local assets, fragments and ARIA references; no orphan pages; 50 projects and 40 gallery photographs; software entities; verified roles; search access and GPTBot exclusion.")


if __name__ == "__main__":
    main()
