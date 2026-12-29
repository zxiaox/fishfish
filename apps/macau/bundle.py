"""Build a single offline HTML page without third-party dependencies."""
from base64 import b64encode
from pathlib import Path

root = Path(__file__).resolve().parent
page = (root / 'index.html').read_text(encoding='utf-8')
icon = b64encode((root / 'icon.svg').read_bytes()).decode()
page = page.replace('icon.svg', 'data:image/svg+xml;base64,' + icon)
css = (root / 'style.css').read_text(encoding='utf-8')
page = page.replace('<link rel="stylesheet" href="style.css">', f'<style>{css}</style>')
for path in ['../../shared/locales/macau/messages.js', 'engine.js', 'app.js']:
    source = (root / path).read_text(encoding='utf-8')
    page = page.replace(f'<script src="{path}"></script>', f'<script>{source}</script>')
output = root.parents[1] / 'dist' / 'Macau.html'
output.parent.mkdir(exist_ok=True)
output.write_text(page, encoding='utf-8')
