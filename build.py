"""Render the report locally before committing changes."""
from pathlib import Path
import markdown

root = Path(__file__).resolve().parent
md = markdown.Markdown(extensions=['tables','toc'], extension_configs={'toc':{'toc_depth':'2'}})
body = md.convert((root/'report.md').read_text(encoding='utf8'))
page = (root/'layout.html').read_text(encoding='utf8')
(root/'index.html').write_text(page.replace('<!-- NAV -->',md.toc).replace('<!-- REPORT -->',body),encoding='utf8')
