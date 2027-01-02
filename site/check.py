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
        self.symbols = set()
        self.index = []
        self.declarations = []
        self.in_code = False
        self.themes = []
        self.canonical = None
        self.feed(file.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            assert attrs["id"] not in self.ids, f"Duplicate id {attrs['id']}"
            self.ids.add(attrs["id"])
        if tag == "article" and attrs.get("class") == "symbol":
            self.symbols.add(attrs["id"])
        if tag == "a" and "data-search" in attrs:
            self.index.append(attrs["href"])
        if tag == "pre":
            self.in_code = True
            self.tokens = set()
            self.language = ""
        if self.in_code and tag == "code":
            self.language = attrs.get("class")
            self.declarations.append("")
        if self.in_code and tag == "span":
            self.tokens.add(attrs.get("class"))
        if attrs.get("id") == "theme":
            assert attrs.get("role") == "radiogroup" and attrs.get("aria-label"), "Missing labeled theme group"
        if tag == "input" and attrs.get("name") == "theme":
            assert attrs.get("type") == "radio" and attrs.get("aria-label"), "Missing labeled theme choice"
            self.themes.append(attrs["value"])
        if attrs.get("rel") == "canonical":
            self.canonical = attrs["href"]
        if "data-bw-copy" in attrs:
            self.copies.append(attrs["data-bw-copy"])
        for key in ("href", "src"):
            if key in attrs:
                self.links.append(attrs[key])

    def handle_data(self, data):
        if self.in_code:
            self.declarations[-1] += data

    def handle_endtag(self, tag):
        if tag == "pre":
            expected = {"tok-string"} if self.language == "language-toml" else {"tok-keyword", "tok-command"}
            assert self.tokens & expected, f"Missing highlighting in {self.declarations[-1][:60]}"
            self.in_code = False


def check_reference(pages):
    index = pages[BASE + "api/"]
    targets = []
    for url, page in pages.items():
        if not url.startswith(BASE + "api/") or page is index:
            continue
        guide = BASE + url.removeprefix(BASE + "api/")
        assert urlsplit(guide).path in page.links, f"Missing example link on {url}"
        assert urlsplit(url).path in pages[guide].links, f"Missing reference link on {guide}"
        assert page.symbols and len(page.declarations) == len(page.symbols), url
        for declaration in page.declarations:
            assert declaration.startswith("pub ") and not re.search(r"\bpriv\b", declaration), declaration
            assert "Result<(\n)" not in declaration, f"Split unit type on {url}"
        for name in page.symbols:
            assert f"#{name}" in page.links, f"Missing local link to {name}"
            targets.append(f"{urlsplit(url).path}#{name}")
    assert sorted(index.index) == sorted(targets), "Search index and reference pages differ"
    return len(targets)


def main():
    pages = {urljoin(BASE, file.parent.relative_to(ROOT).as_posix() + "/"): Page(file)
             for file in ROOT.rglob("index.html")}
    capabilities = ("hosting", "configuration", "formats", "options", "process", "services", "mediator", "policy", "diagnostics", "logging", "sinks", "tasks", "actors", "eventing", "persistence")
    required = {BASE + route for route in ("", "quickstart/", "coverage/", "api/")}
    required.update(BASE + prefix + name + "/" for name in capabilities for prefix in ("", "api/"))
    assert required <= pages.keys(), f"Missing pages {required - pages.keys()}"
    count = check_reference(pages)
    sitemap = ElementTree.parse(ROOT / "sitemap.xml")
    assert {loc.text for loc in sitemap.findall(".//{*}loc")} == pages.keys(), "Stale sitemap"
    for url, page in pages.items():
        assert page.canonical == url, f"Incorrect canonical URL on {url}"
        assert "theme" in page.ids and page.themes == ["light", "dark", "system"], f"Missing theme toggle on {url}"
        assert urlsplit(BASE + "theme.js").path in page.links, f"Missing theme script on {url}"
        if page.copies:
            assert page.declarations == page.copies, f"Highlighted code differs from copy text on {url}"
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
    applications = {"persistence": "recovery/main.blood", "formats": "settings/main.blood", "options": "settings/hosting_tests.blood", "sinks": "logs/main.blood", "process": "daemon/main.blood", "policy": "gate/main.blood", "tasks": "builds/main.blood", "actors": "workers/main.blood"}
    for name in capabilities:
        example = applications.get(name, f"quickstart/{name}.blood")
        source = HERE.parent / "examples" / example
        assert source.read_text() in pages[BASE + name + "/"].copies, f"Stale {name} example"
    supervised = HERE.parent / "examples/jobs/supervised/main.blood"
    assert supervised.read_text() in pages[BASE + "tasks/"].copies, "Stale supervision example"
    assert any("fn run(index: u64)" in decl for decl in pages[BASE + "api/tasks/"].declarations), "Missing worker method"
    timed = HERE.parent / "examples/builds/deadlines/send_tests.blood"
    assert timed.read_text() in pages[BASE + "tasks/"].copies, "Stale send example"
    print(f"Verified {len(pages)} pages, {count} API symbols, links, assets, themes and highlighted code")


if __name__ == "__main__":
    main()
