# Website Wald statt Stall (waldstattstall.at)

Statische Seite auf GitHub Pages, Branch `main`, Ordner `/`.

## Rezepte ändern oder ergänzen
- Rezepte stehen ausschließlich in `rezepte.json`. Nicht in `index.html` oder in `rezepte/*/index.html` von Hand eintragen.
- Danach `python3 build.py` ausführen. Das erzeugt `rezepte/<slug>/index.html`, die Übersicht in `index.html` (zwischen `<!--REZEPTE-START-->` und `<!--REZEPTE-ENDE-->`) und `sitemap.xml`.
- Format je Rezept: 4 Personen, max. 6 Zutatenzeilen, 4 Schritte, 1 Tipp. Felder: slug, art (Hirsch/Reh/Wildschwein/…), farbe, name, hook, zeit, level, personen, zutaten, schritte, tipp, dauer_iso (z. B. PT45M).
- Fotos: `bilder/rezepte/<slug>.jpg`, Querformat 4:3, ideal 1600x1200. Nach dem Hinzufügen `python3 build.py` laufen lassen.
- Pflicht: Wildfaschiertes immer durchgaren (Kern 70 °C); Wildschwein und Dachs nur trichinenuntersucht. build.py setzt die Hinweise automatisch.

## Sonst
- Ton: frech, du-Form, österreichische Begriffe.
- Impressum und Datenschutz stehen in `index.html` (#impressum, #datenschutz). Hosting GitHub Pages, Newsletter Brevo (lädt erst nach Klick).
- Kontakt: servus@waldstattstall.at
