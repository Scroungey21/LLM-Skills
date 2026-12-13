#!/usr/bin/env python3
"""Build one self-contained HTML page from the engine + a course pack.
usage: python3 build.py [course_dir] [out.html]"""
import json, sys, pathlib, html
root = pathlib.Path(__file__).parent
cdir = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else root / 'course'
out = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else root / 'dist' / 'index.html'
meta = json.loads((cdir / 'course.json').read_text())
rd = lambda p: pathlib.Path(p).read_text()
js = lambda s: s.replace('</script', '<\\/script')
packs = '\n'.join(js(rd(cdir / f)) for f in meta['order'])
page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(meta['page_title'])}</title>
<meta name="claude:search" content="{html.escape(meta['search'])}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&family=Press+Start+2P&display=swap" rel="stylesheet">
<style>
{rd(root / 'engine' / 'engine.css')}
</style></head><body>
<header class="top"><a class="logo" href="#home" style="text-decoration:none">{html.escape(meta['title'])}</a><span id="hud" class="row"></span><a class="btn sm" href="#home">MAP</a></header>
<main class="wrap" id="app"><noscript><div class="box"><h1>{html.escape(meta['title'])}</h1><p>{html.escape(meta['tagline'])}</p><p>This course is interactive and needs JavaScript.</p></div></noscript></main>
<script>
{js(rd(root / 'engine' / 'lang.js'))}
</script>
<script>
{js(rd(root / 'engine' / 'ui.js'))}
</script>
<script>
{packs}
QUEST.start({json.dumps({'title': meta['title'], 'tagline': meta['tagline']})});
</script>
</body></html>
"""
out.parent.mkdir(parents=True, exist_ok=True); out.write_text(page)
print(f'built {out} ({len(page)//1024} KB)')
