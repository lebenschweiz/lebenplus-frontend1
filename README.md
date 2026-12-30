# lebenplus-jobs.ch

Statische Job-Seiten (GitHub Pages, Domain in `CNAME`).

- **Seiten** werden aus einer Vorlage erzeugt: `python3 scripts/build_pages.py` (Texte/Kategorien oben in der Datei), danach die `index.html`-Dateien committen.
- **Design**: `assets/site.css` (Lebenplus-Community: Gold auf Schwarz, Schriften Inter + Bricolage wie in der App). **Logik**: `assets/jobs.js`.
- **Bewerbungs-Anfragen** gehen an die Lebenplus-App (`https://app.lebenplus-community.ch/api/jobs-bewerbung`, Versand über Brevo an das Team-Postfach). Kein EmailJS/Gmail mehr.
- **Jobs**: `.github/workflows/scrape.yml` läuft montags, `scraper.py` holt die Stellen über `lebenplus-backend.onrender.com` (Careerjet-API) nach `data/*.json`. Liefert die API nichts, bleiben die alten Dateien stehen.
- Careerjet erlaubt nur freigegebene Server-IPs. Meldet der Lauf `Unauthorized access from IP …`, die IP im Careerjet-Partnerkonto freigeben (die aktuelle IP steht im Log unter „Render aufwecken“).
