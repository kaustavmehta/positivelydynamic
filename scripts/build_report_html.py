"""Render report/REPORT.md as a self-contained HTML page (figures embedded as data URIs) -> report/REPORT.html.
The output is an HTML body fragment with its own <title> and <style>, suitable for direct viewing or artifact publishing."""
import base64, html, os, re
import markdown

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
REP = os.path.join(ROOT, 'report')

def embed_images(md_text):
    def rep(m):
        alt, path = m.group(1), m.group(2)
        p = os.path.join(REP, path)
        if not os.path.exists(p): return m.group(0)
        b64 = base64.b64encode(open(p, 'rb').read()).decode()
        return f'<figure><div class="plate"><img alt="{html.escape(alt)}" src="data:image/png;base64,{b64}" loading="lazy"></div>'
    # image line followed by an italic caption line -> <figure> with <figcaption>
    md_text = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)\n\*(.+?)\*\n', lambda m: rep(m) + f'<figcaption>{m.group(3)}</figcaption></figure>\n', md_text)
    return md_text

def slug(t):
    return re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')

CSS = r"""
:root {
  /* layout: one reading column (~70ch) with a sticky contents rail on wide screens */
  --bg: #f6f8f7; --surface: #ffffff; --fg: #1b211e; --muted: #59645f; --rule: #d9e0dc;
  --accent: #0b7a2e; --accent-soft: #e3f1e7; --code-bg: #ecf1ee;
  --seg-sign: #6a4ce2; --seg-regime: #f47230; --seg-exp: #257de0; --seg-frac: #0b7a2e;
  --f-display: "Space Grotesk", "Helvetica Neue", Arial, sans-serif;
  --f-body: "IBM Plex Sans", "Segoe UI", Roboto, Arial, sans-serif;
  --f-mono: "IBM Plex Mono", ui-monospace, "SFMono-Regular", Menlo, monospace;
}
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
  --bg: #111614; --surface: #171d1a; --fg: #e4eae6; --muted: #9aa7a1; --rule: #2a332e;
  --accent: #55c774; --accent-soft: #1d2d22; --code-bg: #1c2420;
  --seg-sign: #9887ef; --seg-regime: #e76624; --seg-exp: #338ced; --seg-frac: #55c774; color-scheme: dark } }
:root[data-theme="dark"] {
  --bg: #111614; --surface: #171d1a; --fg: #e4eae6; --muted: #9aa7a1; --rule: #2a332e;
  --accent: #55c774; --accent-soft: #1d2d22; --code-bg: #1c2420;
  --seg-sign: #9887ef; --seg-regime: #e76624; --seg-exp: #338ced; --seg-frac: #55c774; color-scheme: dark }
body { background: var(--bg); color: var(--fg); font-family: var(--f-body); font-size: 16px; line-height: 1.6; }
.wrap { max-width: 1180px; margin: 0 auto; padding-block: 2rem 4rem;
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px));
  display: grid; grid-template-columns: minmax(0, 1fr); gap: 2.5rem; }
@media (min-width: 1100px) { .wrap { grid-template-columns: 230px minmax(0, 1fr); } }
nav.toc { font-size: 0.85rem; }
@media (min-width: 1100px) { nav.toc { position: sticky; top: calc(env(safe-area-inset-top, 0px) + 1.5rem); align-self: start; max-height: calc(100vh - 3rem); overflow-y: auto; } }
nav.toc details > summary { cursor: pointer; font-family: var(--f-display); font-weight: 600; color: var(--muted); letter-spacing: 0.06em; text-transform: uppercase; font-size: 0.75rem; padding-block: 0.25rem; }
nav.toc ol { list-style: none; margin: 0.5rem 0 0; padding: 0; display: grid; gap: 0.15rem; }
nav.toc a { color: var(--muted); text-decoration: none; display: block; padding: 0.2rem 0.5rem; border-radius: 4px; }
nav.toc a:hover, nav.toc a:focus-visible { color: var(--fg); background: var(--accent-soft); outline: none; }
main { min-width: 0; max-width: 78ch; }
header.doc { display: grid; gap: 0.9rem; padding-bottom: 1.6rem; border-bottom: 1px solid var(--rule); margin-bottom: 1.2rem; }
.eyebrow { font-family: var(--f-mono); font-size: 0.75rem; letter-spacing: 0.08em; text-transform: uppercase; color: var(--accent); }
h1, h2, h3 { font-family: var(--f-display); line-height: 1.2; text-wrap: balance; }
h1 { font-size: clamp(1.7rem, 3.4vw, 2.5rem); margin: 0; font-weight: 600; }
h2 { font-size: 1.5rem; margin: 2.8rem 0 0.8rem; padding-top: 0.6rem; border-top: 1px solid var(--rule); font-weight: 600; }
h3 { font-size: 1.12rem; margin: 2rem 0 0.6rem; font-weight: 600; }
p, li { max-width: 72ch; }
a { color: var(--accent); }
strong { font-weight: 600; }
code { font-family: var(--f-mono); font-size: 0.86em; background: var(--code-bg); padding: 0.08em 0.35em; border-radius: 4px; overflow-wrap: anywhere; }
hr { border: 0; border-top: 1px solid var(--rule); margin: 2rem 0; }
.bits { display: flex; flex-wrap: wrap; gap: 0.6rem 1.2rem; align-items: flex-end; font-family: var(--f-mono); font-size: 0.8rem; color: var(--muted); }
.bits .word { display: inline-flex; border: 1px solid var(--rule); border-radius: 6px; overflow: hidden; background: var(--surface); }
.bits .b { display: inline-grid; place-items: center; width: 1.35em; height: 1.9em; font-size: 0.95rem; color: var(--fg); border-right: 1px solid var(--rule); font-variant-numeric: tabular-nums; }
.bits .b:last-child { border-right: 0; }
.bits .s { box-shadow: inset 0 -3px 0 var(--seg-sign); } .bits .r { box-shadow: inset 0 -3px 0 var(--seg-regime); }
.bits .e { box-shadow: inset 0 -3px 0 var(--seg-exp); } .bits .f { box-shadow: inset 0 -3px 0 var(--seg-frac); }
.bits .legend { display: flex; flex-wrap: wrap; gap: 0.3rem 0.9rem; }
.bits .legend span::before { content: ""; display: inline-block; width: 0.8em; height: 3px; margin-right: 0.35em; vertical-align: middle; }
.bits .legend .ls::before { background: var(--seg-sign); } .bits .legend .lr::before { background: var(--seg-regime); }
.bits .legend .le::before { background: var(--seg-exp); } .bits .legend .lf::before { background: var(--seg-frac); }
.tablewrap { overflow-x: auto; margin: 1rem 0 1.4rem; border: 1px solid var(--rule); border-radius: 8px; background: var(--surface); }
table { border-collapse: collapse; width: 100%; font-size: 0.86rem; font-variant-numeric: tabular-nums; }
th, td { text-align: left; padding: 0.45rem 0.7rem; border-bottom: 1px solid var(--rule); vertical-align: top; }
th { font-family: var(--f-display); font-weight: 600; font-size: 0.8rem; color: var(--muted); background: var(--bg); position: sticky; top: 0; }
tr:last-child td { border-bottom: 0; }
td { min-width: 6ch; }
figure { margin: 1.6rem 0 2rem; }
figure .plate { background: #ffffff; border: 1px solid var(--rule); border-radius: 8px; padding: 0.6rem; overflow-x: auto; }
figure img { display: block; max-width: 100%; height: auto; margin: 0 auto; }
figcaption { font-size: 0.85rem; color: var(--muted); margin-top: 0.5rem; max-width: 78ch; }
blockquote { margin: 1rem 0; padding: 0.2rem 1rem; border-left: 3px solid var(--accent); color: var(--muted); }
ol, ul { padding-left: 1.3rem; }
li + li { margin-top: 0.25rem; }
:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { * { scroll-behavior: auto !important; } }
html { scroll-behavior: smooth; }
"""

BITS = """<div class="bits" aria-label="posit 16-bit, es = 2, encoding of 1.0">
  <span>posit⟨16,2⟩ of 1.0</span>
  <span class="word">""" + ''.join(
    f'<span class="b {c}">{b}</span>' for b, c in zip('0100000000000000', 's' + 'rr' + 'ee' + 'f' * 11)) + """</span>
  <span class="legend"><span class="ls">sign</span><span class="lr">regime</span><span class="le">exponent</span><span class="lf">fraction (11 bits at 1.0; fewer far from 1)</span></span>
</div>"""

def build():
    md_text = open(os.path.join(REP, 'REPORT.md')).read()
    title_line, rest = md_text.split('\n', 1)
    title = title_line.lstrip('# ').strip()
    sub = ''
    m = re.match(r'\s*\*(.+?)\*\s*\n', rest)
    if m: sub, rest = m.group(1), rest[m.end():]
    # python-markdown needs a blank line before a list that follows a paragraph line
    lines, out = rest.split('\n'), []
    isli = lambda l: bool(re.match(r'\s*([*-]|\d+\.)\s', l))
    for i, l in enumerate(lines):
        if isli(l) and i and lines[i - 1].strip() and not isli(lines[i - 1]) and not lines[i - 1].startswith(('  ', '|')):
            out.append('')
        out.append(l)
    rest = '\n'.join(out)
    rest = embed_images(rest)
    body = markdown.markdown(rest, extensions=['tables', 'fenced_code', 'sane_lists'], output_format='html5')
    body = re.sub(r'<table>', '<div class="tablewrap"><table>', body).replace('</table>', '</table></div>')
    toc = []
    def h2(m):
        t = re.sub('<[^>]+>', '', m.group(1)); sid = slug(t); toc.append((sid, re.sub(r'\s*\(.*?\)\s*$', '', t)))
        return f'<h2 id="{sid}">{m.group(1)}</h2>'
    body = re.sub(r'<h2>(.*?)</h2>', h2, body)
    body = re.sub(r'<h3>(.*?)</h3>', lambda m: f'<h3 id="{slug(re.sub("<[^>]+>", "", m.group(1)))}">{m.group(1)}</h3>', body)
    toc_html = '<nav class="toc" aria-label="Contents"><details id="tocd"><summary>Contents</summary><ol>' + ''.join(
        f'<li><a href="#{sid}">{html.escape(t)}</a></li>' for sid, t in toc) + '</ol></details></nav>'
    page = f"""<title>Posits in ML-Potential MD</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&family=Space+Grotesk:wght@500;600&display=swap">
<style>{CSS}</style>
<div class="wrap">
{toc_html}
<main>
<header class="doc">
  <div class="eyebrow">Emulation study · LJ argon + EMT-trained Cu MLIP · Yosys cost proxy</div>
  <h1>{html.escape(title)}</h1>
  <p style="margin:0;color:var(--muted)">{html.escape(sub)}</p>
  {BITS}
</header>
{body}
</main>
</div>
<script>try {{ if (window.matchMedia('(min-width: 1100px)').matches) document.getElementById('tocd').open = true; }} catch (e) {{}}</script>
"""
    out = os.path.join(REP, 'REPORT.html')
    open(out, 'w').write(page)
    print('wrote', out, f'{os.path.getsize(out)/1e6:.2f} MB')

if __name__ == '__main__':
    build()
