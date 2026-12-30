"""Erzeugt alle Seiten von lebenplus-jobs.ch aus einer Vorlage.

Aufruf:  python3 scripts/build_pages.py
Danach die geänderten index.html-Dateien committen. Design: assets/site.css,
Logik: assets/jobs.js. Texte und Kategorien stehen unten in PAGES.
"""
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://lebenplus-jobs.ch"
APP = "https://app.lebenplus-community.ch"

# slug, Menütitel, Seitentitel, Eyebrow, H1-Teil, Lead, Such-Beispiel
PAGES = [
    ("pflege", "Pflege", "Pflege Jobs Schweiz", "Pflege & Betreuung", "Pflege-Jobs",
     "Stellen für Pflegefachpersonen, FaGe, Spitex und Betreuung – für dich gesammelt.", "Spitex, FaGe, Intensiv"),
    ("aerzte", "Ärzte", "Arzt Jobs Schweiz", "Medizin & Ärzte", "Arzt-Jobs",
     "Stellen für Ärztinnen und Ärzte, Fachärzte und Assistenzärzte in Spitälern und Praxen.", "Facharzt, Assistenzarzt"),
    ("sap", "SAP", "SAP Jobs Schweiz", "SAP & Beratung", "SAP-Jobs",
     "Stellen für SAP-Beraterinnen, ABAP-Entwickler, S/4HANA- und Fiori-Profis.", "ABAP, FI/CO, S/4HANA"),
    ("it", "IT", "IT Jobs Schweiz", "Informatik", "IT-Jobs",
     "Stellen in Software-Entwicklung, Cloud, DevOps, Cybersecurity und Data.", "Python, DevOps, Cloud"),
    ("lehrer", "Lehrer", "Lehrer Jobs Schweiz", "Bildung", "Lehrer-Jobs",
     "Stellen für Lehrpersonen, Dozierende und Pädagogen – vom Kindergarten bis zur Berufsschule.", "Primarstufe, Sek I"),
    ("finanzen", "Finance", "Finance & Banking Jobs Schweiz", "Finance & Banking", "Finance-Jobs",
     "Stellen für Buchhaltung, Controlling, Compliance, Treasury und Banking.", "Controller, Buchhalter"),
    ("bau", "Bau", "Bau & Handwerk Jobs Schweiz", "Bau & Handwerk", "Bau-Jobs",
     "Stellen für Bauleitung, Elektro, Sanitär, Schreinerei und Gebäudetechnik.", "Elektriker, Polier"),
    ("gastronomie", "Gastro", "Gastronomie Jobs Schweiz", "Gastronomie & Hotellerie", "Gastro-Jobs",
     "Stellen für Köche, Service, Hotellerie und Catering.", "Koch, Service, Hotel"),
    ("logistik", "Logistik", "Logistik Jobs Schweiz", "Logistik & Transport", "Logistik-Jobs",
     "Stellen für Lager, Disposition, Supply Chain und Transport.", "Disponent, Lager"),
]
HOME = ("", "Alle Jobs", "Jobs Schweiz", "Stellen in der ganzen Schweiz", "Jobs",
        "Aktuelle Stellen aus vielen Berufsfeldern – wöchentlich aktualisiert. Von Lebenplus, für deinen Start in der Schweiz.",
        "Kaufmann, Verkauf, HR")

ICON_SEARCH = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>'
ICON_PIN = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>'
ICON_GO = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M12 5l7 7-7 7"/></svg>'
ICON_FILE = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"/><path d="M14 2v6h6M12 18v-6M9 15l3-3 3 3"/></svg>'


def nav(active):
    items = [(s, m) for s, m, *_ in PAGES] + [("", "Alle Jobs")]
    out = []
    for slug, label in items:
        href = f"/{slug}/" if slug else "/"
        cur = ' aria-current="page"' if slug == active else ""
        out.append(f'<a href="{href}"{cur}>{escape(label)}</a>')
    return "\n    ".join(out)


def page(p):
    slug, menu, title, eyebrow, h1, lead, example = p
    is_home = slug == ""
    feed = "/data/alle-jobs.json" if is_home else f"/data/{slug}-jobs.json"
    mode = "link" if is_home else "apply"
    url = f"{SITE}/{slug}/" if slug else f"{SITE}/"
    desc = f"{lead} Kostenlos suchen und direkt anfragen."
    full_title = f"{title} – lebenplus-jobs.ch"
    h1_html = f"{escape(h1)} in der <em>Schweiz.</em>"
    return f"""<!DOCTYPE html>
<html lang="de-CH">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{escape(full_title)}</title>
<meta name="description" content="{escape(desc)}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#0c0b09">
<meta property="og:type" content="website">
<meta property="og:title" content="{escape(full_title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/bilder/vierwaldstaettersee.webp">
<link rel="icon" href="/assets/brand/mark.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/brand/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/bricolage-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v=3">
</head>
<body data-feed="{feed}" data-mode="{mode}" data-cat="{escape(menu)}">

<header class="top">
  <div class="wrap top-row">
    <a class="brand" href="/" aria-label="lebenplus-jobs.ch Startseite">
      <img class="mark" src="/assets/brand/mark.svg" alt="" width="32" height="32">
      <img class="word" src="/assets/brand/wordmark.png" alt="Lebenplus" width="117" height="15">
      <span class="tag">Jobs</span>
    </a>
    <a class="btn btn-ghost" href="{APP}" rel="noopener">{ICON_GO.replace('width="16" height="16"', 'width="15" height="15"')}<span>Zur App</span></a>
  </div>
  <nav class="cats" aria-label="Berufsfelder">
    {nav(slug)}
  </nav>
</header>

<main>
<section class="hero">
  <div class="wrap">
    <span class="eyebrow">{escape(eyebrow)}</span>
    <h1>{h1_html}</h1>
    <p class="lead">{escape(lead)}</p>
    <div class="stats">
      <div class="stat"><b id="total">–</b><span>offene Stellen</span></div>
      <div class="stat"><b id="updated">–</b><span>zuletzt aktualisiert</span></div>
      <div class="stat"><b>0 CHF</b><span>für dich kostenlos</span></div>
    </div>
  </div>
</section>

<section class="search">
  <div class="wrap">
    <form class="search-box" id="searchForm" role="search">
      <label class="field"><span class="sr-only">Stichwort</span>{ICON_SEARCH}<input id="q" type="search" enterkeyhint="search" autocomplete="off" placeholder="Stichwort, z. B. {escape(example)}"></label>
      <label class="field"><span class="sr-only">Ort</span>{ICON_PIN}<input id="ort" type="search" enterkeyhint="search" autocomplete="off" placeholder="Ort oder Kanton"></label>
      <button class="btn btn-gold" type="submit">Stellen finden</button>
    </form>
    <div class="chips" id="chips" aria-label="Beliebte Orte"></div>
  </div>
</section>

<section class="results">
  <div class="wrap">
    <div class="results-head">
      <div><h2>Aktuelle Stellen</h2><div class="meta" id="count" aria-live="polite">wird geladen …</div></div>
      <label><span class="sr-only">Sortieren</span>
        <select class="sort" id="sort"><option value="neu">Neueste zuerst</option><option value="az">Titel A–Z</option></select>
      </label>
    </div>
    <div class="list" id="list"></div>
    <div class="more"><button type="button" class="btn btn-ghost" id="more" hidden>Weitere Stellen laden</button></div>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="promo">
      <div>
        <h2>Bewerbung für die Schweiz vorbereiten</h2>
        <p>In der Lebenplus-App findest du Bewerbungstraining, Lohnrechner und Hilfe für deine Unterlagen – Schritt für Schritt, auf Deutsch.</p>
      </div>
      <ul>
        <li><a href="{APP}/tools/bewerbungstraining">Bewerbungstraining<small>20 Module von Lebenslauf bis Interview</small>{ICON_GO}</a></li>
        <li><a href="{APP}/tools/gehaltsrechner">Gehaltsrechner<small>Was verdient man in deinem Beruf?</small>{ICON_GO}</a></li>
        <li><a href="{APP}/tools/bewerbungsenden">Unterlagen prüfen lassen<small>Feedback vom Lebenplus-Team</small>{ICON_GO}</a></li>
      </ul>
    </div>
  </div>
</section>
</main>

<footer>
  <div class="wrap">
    <span>© Lebenplus · Stellen über Careerjet, wöchentlich aktualisiert</span>
    <span><a href="{APP}">Lebenplus-App</a> · <a href="https://lebenplus-community.ch">lebenplus-community.ch</a> · <a href="mailto:lebenschweizconsulting@gmail.com">Kontakt</a></span>
  </div>
</footer>
{"" if is_home else DIALOG}
<script src="/assets/jobs.js?v=3" defer></script>
</body>
</html>
"""


DIALOG = f"""
<dialog class="sheet" id="sheet" aria-labelledby="dTitle">
  <div class="sheet-inner">
    <div class="sheet-head">
      <div class="logo" id="dLogo" aria-hidden="true"></div>
      <div><h2 id="dTitle"></h2><div class="co" id="dCo"></div></div>
      <button type="button" class="close" data-close aria-label="Schliessen"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg></button>
    </div>
    <div class="sheet-body" id="dBody">
      <div class="pills" id="dPills"></div>
      <section class="about" id="dText" hidden><h3>Über die Stelle</h3><div></div><p class="small">Auszug aus dem Inserat. Alle Details schicken wir dir nach deiner Anfrage.</p></section>
      <p class="note"><b>Interessiert?</b> Schick uns eine kurze Anfrage. Das Lebenplus-Team meldet sich mit allen Details zur Stelle und hilft dir bei der Bewerbung.</p>
      <form class="form" id="applyForm">
        <div class="row">
          <div><label for="fName">Name *</label><input type="text" id="fName" name="name" required autocomplete="name" placeholder="Vorname Nachname"></div>
          <div><label for="fEmail">E-Mail *</label><input type="email" id="fEmail" name="email" required autocomplete="email" inputmode="email" placeholder="name@beispiel.ch"></div>
        </div>
        <div><label for="fPhone">Telefon <i>(optional)</i></label><input type="tel" id="fPhone" name="phone" autocomplete="tel" placeholder="+41 79 123 45 67"></div>
        <div><label for="fMsg">Kurze Vorstellung <i>(optional)</i></label><textarea id="fMsg" name="message" placeholder="Was bringst du mit? Ab wann bist du verfügbar?"></textarea></div>
        <div><label>Lebenslauf <i>(optional)</i></label>
          <label class="file">{ICON_FILE}<span>Lebenslauf auswählen (PDF oder Word, max. 5 MB)</span><input type="file" name="lebenslauf" accept=".pdf,.doc,.docx,application/pdf,application/msword,application/vnd.openxmlformats-officedocument.wordprocessingml.document"></label>
        </div>
        <div class="hp" aria-hidden="true"><label>Website<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>
        <label class="consent"><input type="checkbox" name="consent" required> <span>Ich bin einverstanden, dass Lebenplus meine Angaben für diese Anfrage verwendet und mich kontaktiert.</span></label>
        <div class="msg err" id="formErr" role="alert" hidden></div>
        <button type="submit" class="btn btn-gold" id="submitBtn">Anfrage senden</button>
        <p class="small">Kostenlos und unverbindlich. Deine Daten werden verschlüsselt übertragen.</p>
      </form>
      <div class="done" id="done" hidden>
        <div class="ic"><svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg></div>
        <h3>Anfrage gesendet</h3>
        <p>Danke! Das Lebenplus-Team hat deine Anfrage erhalten und meldet sich bald per E-Mail bei dir.</p>
        <button type="button" class="btn btn-ghost" data-close>Weitere Stellen ansehen</button>
      </div>
    </div>
  </div>
</dialog>
"""


def main():
    for p in PAGES + [HOME]:
        slug = p[0]
        out = ROOT / slug / "index.html" if slug else ROOT / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page(p), encoding="utf-8")
        print("geschrieben:", out.relative_to(ROOT))
    urls = [f"{SITE}/"] + [f"{SITE}/{p[0]}/" for p in PAGES]
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{u}</loc><changefreq>weekly</changefreq></url>\n" for u in urls)
        + "</urlset>\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")


if __name__ == "__main__":
    main()
