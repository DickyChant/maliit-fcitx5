"""Build a static project site without copying the checkout or local files."""
from html.parser import HTMLParser
from pathlib import Path
import shutil
import sys
from urllib.parse import urlsplit

src = Path(__file__).resolve().parent
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=False)
(out / 'screenshots').mkdir()
for name in ('compact', 'katakana', 'methods', 'pinyin', 'portrait'):
    shutil.copyfile(src.parent / 'screenshots' / (name + '.png'), out / 'screenshots' / (name + '.png'))


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = []

    def handle_starttag(self, tag, attrs):
        for attr, value in attrs:
            if attr == 'id':
                self.ids.add(value)
            if attr in ('href', 'src'):
                self.links.append(urlsplit(value))


pages = {}
for name in ('index.html', 'guide.html'):
    shutil.copyfile(src / name, out / name)
    page = Links()
    page.feed((out / name).read_text())
    pages[name] = page
for name, page in pages.items():
    for link in page.links:
        if link.scheme or link.netloc:
            continue
        dest = link.path or name
        if not (out / dest).is_file() or (link.fragment and link.fragment not in pages[dest].ids):
            raise SystemExit(f'Broken link in {name} to {link.geturl()}')
