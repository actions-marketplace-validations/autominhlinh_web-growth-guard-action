"""Make a disposable test snapshot. Never generate a real baseline from the candidate."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from urllib.request import urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gate import WHEEL, install_engine

root = Path("candidate")
root.mkdir()
url = "https://example.invalid/"
(root / "index.html").write_text(
    '<!doctype html><html lang="en"><head><title>Test</title>'
    '<meta name="description" content="Sample">'
    '<link rel="canonical" href="https://example.invalid/">'
    '</head><body>Sample</body></html>', encoding="utf-8"
)
manifest = {"origin": url[:-1], "sitemap": None, "pages": [
    {"url": url, "file": "index.html", "indexable": True,
     "language": "en", "canonical": url, "alternates": {}}
]}
(root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
with TemporaryDirectory() as temp, urlopen(WHEEL, timeout=20) as response:
    install_engine(temp, response.read(1048576))
    from web_growth_guard.core import audit
    with open("audit.json", "x", encoding="utf-8") as output:
        json.dump(audit(root), output)
