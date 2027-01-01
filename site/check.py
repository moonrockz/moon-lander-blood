"""Check the published project path without a web server or external requests."""
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
ROOT = HERE / "dist/moon-lander-blood"
BASE = "https://moonrockz.github.io/moon-lander-blood/"


class Page(HTMLParser):
    def __init__(self, file):
        super().__init__()
        self.links = []
        self.ids = set()
        self.copies = []
        self.canonical = None
        self.feed(file.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if attrs.get("rel") == "canonical":
            self.canonical = attrs["href"]
        if "data-bw-copy" in attrs:
            self.copies.append(attrs["data-bw-copy"])
        for key in ("href", "src"):
            if key in attrs:
                self.links.append(attrs[key])


def main():
    pages = {urljoin(BASE, file.parent.relative_to(ROOT).as_posix() + "/"): Page(file)
             for file in ROOT.rglob("index.html")}
    required = {BASE + route for route in ("", "quickstart/", "hosting/", "configuration/", "mediator/", "coverage/")}
    assert required <= pages.keys(), f"Missing pages {required - pages.keys()}"
    sitemap = ElementTree.parse(ROOT / "sitemap.xml")
    assert {loc.text for loc in sitemap.findall(".//{*}loc")} == pages.keys(), "Stale sitemap"
    for url, page in pages.items():
        assert page.canonical == url, f"Incorrect canonical URL on {url}"
        for link in page.links:
            target = urljoin(url, link)
            if urlsplit(target).netloc != urlsplit(BASE).netloc or target == "https://moonrockz.github.io/":
                continue
            path, _, fragment = target.partition("#")
            assert path.startswith(BASE), f"{link} on {url} escapes the project path"
            if path in pages:
                assert not fragment or fragment in pages[path].ids, f"Missing anchor {target}"
            else:
                assert (ROOT / path.removeprefix(BASE)).is_file(), f"Missing {link} on {url}"
    for asset in re.findall(r'url\(([^)]+)\)', (ROOT / "style.css").read_text()):
        assert (ROOT / asset.strip('"\'')).is_file(), f"Missing CSS asset {asset}"
    for name in ("hosting", "configuration", "mediator"):
        source = HERE.parent / f"examples/quickstart/{name}.blood"
        assert source.read_text() in pages[BASE + name + "/"].copies, f"Stale {name} example"
    print(f"Verified {len(pages)} pages, site links, assets and copyable Blood examples")


if __name__ == "__main__":
    main()
