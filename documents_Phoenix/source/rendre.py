#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Markdown -> HTML paginé -> PDF A4, via Chromium (Playwright)."""
import re, sys, unicodedata, pathlib, asyncio
import markdown

CSS = """
@page { size: A4; margin: 17mm 16mm 18mm 16mm; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body {
  font-family: "Charter", "Bitstream Charter", "DejaVu Serif", Georgia, serif;
  font-size: 9.6pt; line-height: 1.46; color: #14171c; margin: 0;
  text-align: left; hyphens: none;
}
p, li, td, th { orphans: 3; widows: 3; }

/* ---- couverture ---- */
.cover { box-sizing: border-box; height: 252mm; display: flex; flex-direction: column;
         justify-content: center; padding-bottom: 22mm; break-after: page; }
.cover .projet { font-family: "Carlito","DejaVu Sans",sans-serif;
  font-size: 8.4pt; letter-spacing: .16em; text-transform: uppercase;
  color: #7a8290; margin-bottom: 6mm; }
.cover h1 { font-size: 25pt; line-height: 1.16; margin: 0 0 5mm 0;
  font-weight: 600; letter-spacing: -0.012em; border: 0; padding: 0; }
.cover .st { font-size: 11.4pt; color: #3d4654; line-height: 1.5;
  max-width: 125mm; margin: 0 0 11mm 0; }
.cover .rule { width: 34mm; height: 2.4pt; background: #b4462d; margin-bottom: 10mm; }
.cover .meta { font-family: "Carlito","DejaVu Sans",sans-serif; font-size: 8.6pt;
  color: #6b7482; line-height: 1.85; }
.cover .meta b { color: #14171c; font-weight: 600; }

/* ---- titres ---- */
h1, h2, h3, h4 { font-family: "Carlito","DejaVu Sans",sans-serif;
  color: #0f1216; break-after: avoid; break-inside: avoid; font-weight: 600;
  letter-spacing: -0.008em; }
h2 + p, h3 + p, h2 + table, h3 + table, h2 + blockquote { break-before: avoid; }
h1 { font-size: 16pt; margin: 0 0 5mm 0; padding-bottom: 2.6mm;
     border-bottom: 1.6pt solid #14171c; }
h2 { font-size: 12.4pt; margin: 8.5mm 0 3.2mm 0; }
h2::before { content: ""; display: block; width: 11mm; height: 1.7pt;
  background: #b4462d; margin-bottom: 2.4mm; }
h3 { font-size: 10.2pt; margin: 6mm 0 2.4mm 0; color: #2a3340; }
h4 { font-size: 9.6pt; margin: 4.5mm 0 1.8mm 0; color: #2a3340; }
p { margin: 0 0 2.7mm 0; }
strong { font-weight: 600; color: #000; }
em { font-style: italic; }
a { color: #8d3722; text-decoration: none; }

/* ---- listes ---- */
ul, ol { margin: 0 0 2.9mm 0; padding-left: 5.4mm; }
li { margin-bottom: 1.3mm; }
li > p { margin-bottom: 1.3mm; }

/* ---- tableaux ---- */
table { border-collapse: collapse; width: 100%; margin: 3.2mm 0 4mm 0;
  font-size: 8.7pt; break-inside: auto; }
thead { display: table-header-group; }
tr { break-inside: avoid; }
th { font-family: "Carlito","DejaVu Sans",sans-serif; font-size: 8pt;
  font-weight: 600; text-align: left; vertical-align: bottom;
  background: #eef0f3; color: #2a3340; padding: 1.5mm 2mm;
  border-bottom: 1pt solid #9aa3b0; }
td { padding: 1.4mm 2mm; border-bottom: .4pt solid #dce0e6; vertical-align: top; }
tbody tr:nth-child(even) td { background: #f8f9fb; }
td:first-child, th:first-child { padding-left: 0.6mm; }

/* ---- citations : formules et encadrés ---- */
blockquote { margin: 3.2mm 0; padding: 2.4mm 0 2.4mm 4mm;
  border-left: 2.2pt solid #b4462d; background: #faf6f4;
  break-inside: avoid; }
blockquote p { margin: 0 0 1.9mm 0; }
blockquote p:last-child { margin-bottom: 0; }

/* ---- code ---- */
code { font-family: "DejaVu Sans Mono", monospace; font-size: 8.5pt;
  background: #eef0f3; padding: 0.3mm 0.9mm; border-radius: .7mm; color: #1d2430; }
th code, td code { font-size: 8pt; }
pre { background: #f3f5f8; border: .4pt solid #d7dbe2; border-radius: 1mm;
  padding: 2.6mm 3mm; margin: 3mm 0; break-inside: avoid; overflow: visible; }
pre code { background: none; padding: 0; font-size: 8.2pt; line-height: 1.42; }

/* ---- filets de section ---- */
hr { border: 0; height: 0; border-top: .5pt solid #d2d7de; margin: 7mm 0 0 0; }
"""

FOOTER = """
<div style="width:100%;font-family:Carlito,sans-serif;font-size:7pt;color:#8b94a1;
 padding:0 16mm;display:flex;justify-content:space-between;">
  <span>__DOC__</span><span class="pageNumber"></span>
</div>"""

def slug(texte):
    t = texte.strip().lower()
    t = re.sub(r'[*`_\[\]()]', '', t)
    t = ''.join(c for c in t if unicodedata.category(c)[0] in 'LNZ' or c in '- ')
    return re.sub(r'[\s]+', '-', t.strip())


def aerer_citations(md):
    """Dans une citation, chaque formule doit etre son propre paragraphe :
    on insere une ligne de citation vide avant toute ligne qui commence une
    nouvelle formule, sinon markdown les colle toutes sur une seule ligne."""
    AMORCES = ('`', 'ici :', 'here:', 'avec un écran', 'with one shield',
               'arrachement', 'peel-off', 'pull-off')
    sortie = []
    for ligne in md.split('\n'):
        if ligne.startswith('> ') and sortie and sortie[-1].startswith('> ') \
           and sortie[-1].strip() != '>':
            reste = ligne[2:]
            if any(reste.startswith(a) for a in AMORCES):
                sortie.append('>')
        sortie.append(ligne)
    return '\n'.join(sortie)

def en_html(md_source, titre, sous_titre, meta):
    corps = md_source.split('\n', 1)[1] if md_source.startswith('# ') else md_source
    corps = aerer_citations(corps)
    # le premier paragraphe (chapeau) et la suite
    html = markdown.markdown(corps, extensions=['tables', 'sane_lists', 'attr_list',
                                                'fenced_code', 'md_in_html'])
    # en-têtes de tableau entièrement vides : on supprime le thead
    html = re.sub(r'<thead>\s*<tr>(?:\s*<th[^>]*>\s*</th>\s*)+</tr>\s*</thead>',
                  '', html)
    # ancres GitHub sur les titres, pour que le sommaire fonctionne
    def ancre(m):
        niveau, contenu = m.group(1), m.group(2)
        brut = re.sub(r'<[^>]+>', '', contenu)
        return '<h%s id="%s">%s</h%s>' % (niveau, slug(brut), contenu, niveau)
    html = re.sub(r'<h([2-4])>(.*?)</h\1>', ancre, html, flags=re.S)
    lignes_meta = '\n'.join('<div>%s</div>' % l for l in meta)
    return """<!doctype html><html lang="%s"><head><meta charset="utf-8">
<title>%s</title><style>%s</style></head><body>
<div class="cover">
  <div class="projet">Modèle avion RC &mdash; chasseur miniature 1/7</div>
  <h1>%s</h1>
  <div class="rule"></div>
  <div class="st">%s</div>
  <div class="meta">%s</div>
</div>
%s
</body></html>""" % (meta[-1][:2].lower() if False else 'fr', titre, CSS,
                     titre, sous_titre, lignes_meta, html)

async def en_pdf(chemin_html, chemin_pdf, nom_pied):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        nav = await p.chromium.launch()
        page = await nav.new_page()
        await page.goto('file://' + str(chemin_html))
        await page.emulate_media(media='print')
        await page.pdf(path=str(chemin_pdf), format='A4',
                       print_background=True,
                       display_header_footer=True,
                       header_template='<div></div>',
                       footer_template=FOOTER.replace('__DOC__', nom_pied),
                       margin={'top': '17mm', 'bottom': '18mm',
                               'left': '16mm', 'right': '16mm'})
        await nav.close()

if __name__ == '__main__':
    src, dest, titre, sous_titre, pied, langue = sys.argv[1:7]
    meta = sys.argv[7:]
    md = pathlib.Path(src).read_text(encoding='utf-8')
    html = en_html(md, titre, sous_titre, meta).replace('lang="fr"', 'lang="%s"' % langue)
    tmp = pathlib.Path(dest).with_suffix('.html')
    tmp.write_text(html, encoding='utf-8')
    asyncio.run(en_pdf(tmp.resolve(), pathlib.Path(dest).resolve(), pied))
    print('%s  (%.0f Ko)' % (dest, pathlib.Path(dest).stat().st_size/1024))
