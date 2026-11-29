#!/usr/bin/env python3
"""Erzeugt die Rezeptseiten von Wald statt Stall aus rezepte.json.

Aufruf im Repo-Ordner:  python3 build.py

- schreibt rezepte/<slug>/index.html (eine Seite je Rezept)
- schreibt die Rezept-Übersicht in index.html (zwischen den REZEPTE-Markern)
- schreibt sitemap.xml

Fotos: bilder/rezepte/<slug>.jpg (Querformat, ideal 1600x1200).
Fehlt ein Foto, zeigt die Seite eine farbige Fläche mit dem Rezeptnamen.
"""
import html
import json
import os
import re
from datetime import date

SITE = "https://waldstattstall.at"
ROOT = os.path.dirname(os.path.abspath(__file__))
E = html.escape


def foto(slug):
    for ext in ("jpg", "webp", "png"):
        rel = f"bilder/rezepte/{slug}.{ext}"
        if os.path.exists(os.path.join(ROOT, rel)):
            return "/" + rel
    return None


def font_css():
    idx = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    faces = re.findall(r"@font-face\{[^}]*\}", idx)
    return "\n".join(f.replace("url(fonts/", "url(/fonts/") for f in faces)


def hinweise(r):
    txt = " ".join(r["zutaten"]).lower()
    out = []
    if "faschiert" in txt:
        out.append("Wildfaschiertes immer ganz durchgaren: innen nicht mehr rosa, Kerntemperatur mindestens 70 °C.")
    if "wildschwein" in txt or "wildsau" in txt or "dachs" in txt:
        out.append("Wildschwein nur mit amtlicher Trichinenuntersuchung kaufen und verarbeiten.")
    return out


def karte(r, h="h3"):
    bild = foto(r["slug"])
    ph = f'<div class="ph"><img src="{bild}" alt="{E(r["name"])}" loading="lazy" width="1600" height="1200"></div>' if bild else ""
    return f'''<a class="rc" href="/rezepte/{r["slug"]}/" data-art="{E(r["art"])}" style="--c:{r["farbe"]}">
      {ph}<div class="lab"><small>{E(r["art"])}</small><{h}>{E(r["name"])}</{h}><p>{E(r["hook"])}</p></div>
      <div class="mt"><span>Für <b>{r["personen"]} Personen</b></span><span>Zeit <b>{E(r["zeit"])}</b></span><span class="go">Zum Rezept →</span></div>
    </a>'''


def jsonld(r, bild):
    data = {
        "@context": "https://schema.org",
        "@type": "Recipe",
        "name": r["name"],
        "description": r["hook"],
        "image": [SITE + (bild or "/og.png")],
        "author": {"@type": "Organization", "name": "Wald statt Stall"},
        "recipeYield": f'{r["personen"]} Portionen',
        "totalTime": r["dauer_iso"],
        "recipeCategory": "Hauptgericht",
        "recipeCuisine": "Österreichisch",
        "keywords": f'Wild, Wildbret, {r["art"]}, regional',
        "recipeIngredient": r["zutaten"],
        "recipeInstructions": [{"@type": "HowToStep", "text": s} for s in r["schritte"]],
    }
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")


SEITE = """<!DOCTYPE html>
<html lang="de-AT">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name} · Wald statt Stall</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Wald statt Stall">
<meta property="og:title" content="{name}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{ogimg}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{ld}</script>
<style>
/* VOICE wie die Startseite: frech, klar, Kochbuch zum Mitlesen am Herd
   IDEA Rezeptkarte vom Fleischhauer: Farbfeld der Wildart, Zutatenzettel zum Abhaken
   PICTURE Rezeptfoto groß oben, ohne Foto ein Farbfeld mit dem Namen
   COLOUR Fichtengrün #0e2a1e, Signalorange #ff5f0f, Weiß, Farbe der Wildart
   TYPE Anton + Work Sans
   LAYOUT Desktop: Foto links, Titel rechts; darunter Zutaten (sticky) neben Schritten. Handy: alles gestapelt */
{fonts}
:root{{color-scheme:light dark;--bg:light-dark(#ffffff,#0b1712);--ink:light-dark(#111a15,#eef2ee);--soft:light-dark(#4a564f,#a9b6ae);--line:light-dark(#dfe5e1,#23362c);--card:light-dark(#ffffff,#112219);--tint:light-dark(#f2f5f3,#0f1f17);--spruce:#0e2a1e;--orange:#ff5f0f;--red:#8c1c24}}
:root[data-theme=light]{{color-scheme:light}}
:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
html{{scroll-padding-top:80px}}
body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 "Work Sans",system-ui,sans-serif;overflow-x:clip}}
a{{color:inherit}}
img{{max-width:100%;display:block}}
h1,h2,h3{{font-family:Anton,Impact,"Arial Narrow",sans-serif;font-weight:400;line-height:1.05;margin:0;text-wrap:balance}}
.w{{max-width:1240px;margin:0 auto;padding-inline:max(5vw,16px)}}
nav{{position:sticky;top:0;z-index:5;background:var(--spruce);color:#fff}}
nav .w{{max-width:none;display:flex;flex-wrap:wrap;align-items:center;gap:6px 22px;padding-block:12px}}
nav .logo{{font-family:Anton,Impact,sans-serif;font-size:22px;text-decoration:none;margin-right:auto}}
nav .logo span{{color:var(--orange)}}
nav .links{{display:flex;gap:18px}}
nav .links a{{text-decoration:none;font-weight:500;padding:8px 0;opacity:.9;white-space:nowrap}}
nav .links a:hover{{opacity:1;text-decoration:underline;text-decoration-color:var(--orange);text-underline-offset:5px}}
a:focus-visible,button:focus-visible,input:focus-visible{{outline:3px solid var(--orange);outline-offset:3px}}
.crumb{{font-size:14px;color:var(--soft);padding-block:18px 0}}
.crumb a{{color:var(--soft)}}
.top{{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:28px 48px;align-items:center;padding-block:18px 40px}}
.ph{{position:relative;aspect-ratio:4/3;border-radius:6px;overflow:hidden;background:var(--c);display:flex;align-items:flex-end;padding:24px}}
.ph img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
.ph{{margin:0}}
.ph figcaption{{position:absolute;right:10px;bottom:10px;background:rgba(0,0,0,.55);color:#fff;font-size:12px;padding:3px 8px;border-radius:3px}}
.ph .ini{{font-family:Anton,Impact,sans-serif;font-size:clamp(48px,7vw,96px);line-height:.95;color:#fff;text-wrap:balance}}
.tag{{display:inline-block;background:var(--c);color:#fff;font-size:14px;font-weight:700;padding:4px 12px;border-radius:999px;margin-bottom:14px}}
h1{{font-size:clamp(42px,6vw,72px)}}
.hook{{font-size:19px;color:var(--soft);margin:14px 0 20px}}
.meta{{display:flex;flex-wrap:wrap;gap:10px}}
.meta div{{border:1px solid var(--line);border-radius:6px;padding:10px 16px;min-width:7.5em}}
.meta small{{display:block;font-size:13px;color:var(--soft)}}
.meta b{{font-size:18px;white-space:nowrap}}
.hd.nf{{background:var(--c);color:#fff;margin-bottom:40px}}
.hd.nf .crumb,.hd.nf .crumb a{{color:#fff;opacity:.85}}
.hd.nf .top{{grid-template-columns:minmax(0,1fr);padding-block:12px 44px}}
.hd.nf .tag{{background:#fff;color:#111a15}}
.hd.nf .hook{{color:#fff;opacity:.92;max-width:60ch}}
.hd.nf .meta div{{border-color:rgba(255,255,255,.4)}}
.hd.nf .meta small{{color:#fff;opacity:.8}}
.body{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.6fr);gap:32px 56px;align-items:start;padding-block:8px 56px}}
.zut{{background:var(--tint);border-radius:6px;padding:24px}}
@media(min-width:861px){{.zut{{position:sticky;top:84px}}}}
h2{{font-size:32px;margin-bottom:14px}}
.zut ul{{list-style:none;margin:0;padding:0;display:grid;gap:4px}}
.zut label{{display:grid;grid-template-columns:24px minmax(0,1fr);gap:12px;align-items:start;padding:8px 0;cursor:pointer;border-bottom:1px solid var(--line)}}
.zut input{{width:20px;height:20px;margin:3px 0 0;accent-color:var(--orange)}}
.zut input:checked+span{{text-decoration:line-through;color:var(--soft)}}
.zut .hint{{font-size:13px;color:var(--soft);margin:12px 0 0}}
.steps{{list-style:none;margin:0;padding:0;display:grid;gap:22px;counter-reset:s}}
.steps li{{display:grid;grid-template-columns:56px minmax(0,1fr);gap:16px;align-items:start;counter-increment:s}}
.steps li::before{{content:counter(s);font-family:Anton,Impact,sans-serif;font-size:30px;line-height:1;width:56px;height:56px;border-radius:50%;background:var(--spruce);color:#fff;display:grid;place-items:center}}
.steps p{{margin:10px 0 0}}
.box{{margin-top:28px;padding:16px 18px;border-left:5px solid var(--orange);background:var(--tint);border-radius:0 6px 6px 0}}
.box.warn{{border-color:var(--red)}}
.box b{{display:block;margin-bottom:2px}}
.box p{{margin:0}}
.more{{background:var(--tint);padding-block:48px}}
.more h2{{margin-bottom:20px}}
.grid{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px}}
{rccss}
.cta{{background:var(--spruce);color:#fff;padding-block:44px}}
.cta .w{{display:flex;flex-wrap:wrap;gap:16px 40px;align-items:center;justify-content:space-between}}
.cta h2{{margin:0 0 6px}}
.cta p{{margin:0;color:#d6e2da;max-width:60ch}}
.btn{{display:inline-flex;align-items:center;min-height:48px;padding:0 22px;border-radius:4px;background:var(--orange);color:#140800;font-weight:700;text-decoration:none}}
footer{{background:#07130d;color:#b8c7be;font-size:15px;padding-block:28px}}
footer .w{{display:flex;flex-wrap:wrap;justify-content:space-between;gap:12px 40px}}
footer b{{color:#fff}}
footer a{{color:#b8c7be}}
@media(max-width:860px){{.top,.body{{grid-template-columns:minmax(0,1fr)}}.grid{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
@media(max-width:600px){{nav .w{{padding-block:8px;gap:0}}nav .logo{{width:100%}}nav .links{{overflow-x:auto;scrollbar-width:none}}.grid{{grid-template-columns:minmax(0,1fr)}}.steps li{{grid-template-columns:44px minmax(0,1fr)}}.steps li::before{{width:44px;height:44px;font-size:24px}}.steps p{{margin-top:6px}}}}
@media print{{nav,.more,.cta,footer,.crumb{{display:none}}.body{{grid-template-columns:1fr 1.6fr}}.zut{{position:static}}}}
</style>
</head>
<body>
<nav aria-label="Hauptnavigation"><div class="w">
  <a class="logo" href="/">Wald statt <span>Stall</span></a>
  <div class="links"><a href="/#rezepte">Rezepte</a><a href="/#warum">Warum Wild</a><a href="/#kaufen">Wo kaufen</a><a href="/#regeln">Regeln</a><a href="/#mitmachen">Saisonbrief</a></div>
</div></nav>

<main style="--c:{farbe}">
  <header class="hd{nf}">
  <div class="w crumb"><a href="/#rezepte">Alle Rezepte</a> › {art}</div>
  <div class="w top">
    {phdiv}
    <div>
      <span class="tag">{art}</span>
      <h1>{name}</h1>
      <p class="hook">{hook}</p>
      <div class="meta">
        <div><small>Für</small><b>{personen} Personen</b></div>
        <div><small>Zeit</small><b>{zeit}</b></div>
        <div><small>Level</small><b>{level}</b></div>
      </div>
    </div>
  </div>
  </header>
  <div class="w body">
    <section class="zut" aria-labelledby="h-zut">
      <h2 id="h-zut">Du brauchst</h2>
      <ul>{zutaten}</ul>
      <p class="hint">Tipp zum Abhaken beim Einkaufen oder Kochen.</p>
    </section>
    <section aria-labelledby="h-st">
      <h2 id="h-st">So geht's</h2>
      <ol class="steps">{schritte}</ol>
      <div class="box"><b>Tipp</b><p>{tipp}</p></div>
      {warn}
    </section>
  </div>
</main>

<section class="more" aria-labelledby="h-more"><div class="w">
  <h2 id="h-more">Noch mehr Wild</h2>
  <div class="grid">{mehr}</div>
</div></section>

<section class="cta"><div class="w">
  <div><h2>Der Saisonbrief. 4× im Jahr.</h2><p>Was gerade Saison hat, wann du wo frisches Wild bekommst, und Infos, die nicht auf Instagram landen.</p></div>
  <a class="btn" href="/#mitmachen">Zum Saisonbrief</a>
</div></section>

<footer><div class="w">
  <div><b>Wald statt Stall</b><br>Moderne Wildküche aus Österreich</div>
  <div>waldstattstall.at<br>Instagram, TikTok, Pinterest: @waldstattstall</div>
  <div><a href="/#regeln">Sicherheit</a> · <a href="/#impressum">Impressum</a> · <a href="/#datenschutz">Datenschutz</a></div>
</div></footer>
</body>
</html>
"""


def main():
    rezepte = json.load(open(os.path.join(ROOT, "rezepte.json"), encoding="utf-8"))
    fonts = font_css()
    rccss = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    rccss = "\n".join(l for l in rccss.splitlines() if l.startswith((".rc", "@media(prefers-reduced-motion:reduce){.rc")))
    for i, r in enumerate(rezepte):
        bild = foto(r["slug"])
        url = f'{SITE}/rezepte/{r["slug"]}/'
        andere = [rezepte[(i + k) % len(rezepte)] for k in (1, 2, 3)]
        warn = "".join(f'<div class="box warn"><b>Wichtig</b><p>{E(t)}</p></div>' for t in hinweise(r))
        seite = SEITE.format(
            name=E(r["name"]), desc=E(f'{r["hook"]} Wildrezept für {r["personen"]} Personen, {r["zeit"]}.'),
            url=url, ogimg=SITE + (bild or "/og.png"), ld=jsonld(r, bild), fonts=fonts, rccss=rccss,
            farbe=r["farbe"], art=E(r["art"]), hook=E(r["hook"]), personen=r["personen"],
            zeit=E(r["zeit"]), level=E(r["level"]), tipp=E(r["tipp"]), warn=warn,
            phdiv=f'<figure class="ph"><img src="{bild}" alt="{E(r["name"])}" width="1600" height="1200"><figcaption>KI-Bild. Echtes Wild.</figcaption></figure>' if bild else "",
            nf="" if bild else " nf",
            zutaten="".join(f'<li><label><input type="checkbox"><span>{E(z)}</span></label></li>' for z in r["zutaten"]),
            schritte="".join(f"<li><p>{E(s)}</p></li>" for s in r["schritte"]),
            mehr="".join(karte(a) for a in andere),
        )
        ziel = os.path.join(ROOT, "rezepte", r["slug"])
        os.makedirs(ziel, exist_ok=True)
        open(os.path.join(ziel, "index.html"), "w", encoding="utf-8").write(seite)

    idx_path = os.path.join(ROOT, "index.html")
    idx = open(idx_path, encoding="utf-8").read()
    block = "<!--REZEPTE-START-->\n" + "\n".join(karte(r) for r in rezepte) + "\n<!--REZEPTE-ENDE-->"
    idx = re.sub(r"<!--REZEPTE-START-->.*?<!--REZEPTE-ENDE-->", lambda m: block, idx, flags=re.S)
    open(idx_path, "w", encoding="utf-8").write(idx)

    heute = date.today().isoformat()
    urls = [f"{SITE}/"] + [f'{SITE}/rezepte/{r["slug"]}/' for r in rezepte]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(f"  <url><loc>{u}</loc><lastmod>{heute}</lastmod></url>\n" for u in urls)
    sm += "</urlset>\n"
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write(sm)
    print(f"{len(rezepte)} Rezeptseiten gebaut, Übersicht und sitemap.xml aktualisiert.")


if __name__ == "__main__":
    main()
