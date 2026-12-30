import requests
import json
import os
import re
import html as htmllib
from datetime import datetime

BACKEND_URL = 'https://lebenplus-backend.onrender.com/api/jobs'
PAGE_SIZE   = 20
PAGES       = 50

ALLE_KEYWORDS = [
    'Kaufmann Kauffrau',
    'Verkauf Detailhandel',
    'Logistik Transport',
    'Buchhaltung Finanzen',
    'Marketing Kommunikation',
    'HR Personal Recruiting',
    'Gastronomie Koch',
    'Reinigung Hauswirtschaft',
    'Lager Produktion',
    'Kundenservice Support',
    'Bauleiter Architekt',
    'Lehrer Pädagoge',
    'Sozialarbeit Betreuung',
    'Pharma Chemie',
    'Recht Anwalt',
]

KATEGORIEN = [
    {
        'name': 'pflege',
        'keywords': ['Pflege', 'Pflegefachperson', 'Pflegefachmann', 'Pflegefachfrau',
                     'Krankenpflege', 'Spitex', 'FaGe', 'Betagtenpflege', 'Heimleitung'],
        'location': 'Schweiz',
        'output': 'data/pflege-jobs.json',
    },
    {
        'name': 'sap',
        'keywords': ['SAP', 'ABAP', 'Fiori', 'S4HANA', 'IT', 'Software',
                     'Informatik', 'Entwickler', 'DevOps', 'Cloud', 'Cybersecurity', 'Data'],
        'location': 'Schweiz',
        'output': 'data/sap-jobs.json',
    },
    {
        'name': 'it',
        'keywords': ['Software', 'Entwickler', 'Informatik', 'DevOps', 'Cloud',
                     'Cybersecurity', 'Data Scientist', 'Programmer', 'Frontend', 'Backend'],
        'location': 'Schweiz',
        'output': 'data/it-jobs.json',
    },
    {
        'name': 'lehrer',
        'keywords': ['Lehrer', 'Lehrperson', 'Dozent', 'Pädagoge', 'Schulleiter',
                     'Kindergarten', 'Primarstufe', 'Sekundarstufe', 'Berufsschule'],
        'location': 'Schweiz',
        'output': 'data/lehrer-jobs.json',
    },
    {
        'name': 'aerzte',
        'keywords': ['Arzt', 'Ärztin', 'Facharzt', 'Assistenzarzt', 'Hausarzt',
                     'Oberarzt', 'Chefarzt', 'Medizin', 'Spital', 'Klinik'],
        'location': 'Schweiz',
        'output': 'data/aerzte-jobs.json',
    },
    {
        'name': 'finanzen',
        'keywords': ['Buchhalter', 'Controller', 'Compliance', 'Finance', 'Banking', 'Treasury', 'Finanzanalyst'],
        'location': 'Schweiz',
        'output': 'data/finanzen-jobs.json',
    },
    {
        'name': 'bau',
        'keywords': ['Bauleiter', 'Elektriker', 'Maurer', 'Schreiner', 'Sanitär', 'Polier', 'Architekt', 'Gebäudetechnik'],
        'location': 'Schweiz',
        'output': 'data/bau-jobs.json',
    },
    {
        'name': 'gastronomie',
        'keywords': ['Koch', 'Küchenchef', 'Service', 'Hoteldirektor', 'Gastronomie', 'Restaurant', 'Hotellerie', 'Catering'],
        'location': 'Schweiz',
        'output': 'data/gastronomie-jobs.json',
    },
    {
        'name': 'logistik',
        'keywords': ['Logistik', 'Lager', 'Transport', 'Disponent', 'Supply Chain', 'Spediteur', 'Fahrer'],
        'location': 'Schweiz',
        'output': 'data/logistik-jobs.json',
    },
    {
        'name': 'alle',
        'keywords': ALLE_KEYWORDS,
        'location': 'Schweiz',
        'output': 'data/alle-jobs.json',
    },
]

# Begriffe die im Titel vorkommen → Job wird aus alle-jobs.json herausgefiltert
ERRORS = []  # Fehlerantworten der Job-API (für den Abschlussbericht)

FILTER_BEGRIFFE = [
    'pflege', 'pflegefach', 'arzt', 'ärztin', 'apothek',
    'sap', 'software', 'entwickler', 'informatik', 'devops',
    'cloud', 'cybersecurity', 'data scientist', 'frontend',
    'backend', 'ingenieur', 'maschinenbau', 'elektriker',
    'en-', ' it ', 'programmer',
]


def filter_jobs(jobs):
    """Filtert Jobs heraus deren Titel einen der FILTER_BEGRIFFE enthält."""
    def is_excluded(job):
        title = (job.get('title') or '').lower()
        return any(term in title for term in FILTER_BEGRIFFE)
    return [j for j in jobs if not is_excluded(j)]


TEXT_MAX = 900  # Zeichen Beschreibung pro Stelle (hält die JSON-Dateien klein)


def clean_text(raw):
    """Beschreibung als reiner Text: ohne HTML, Leerraum zusammengefasst, gekürzt."""
    t = re.sub(r'<\s*(br|/p|/li|/div)[^>]*>', '\n', raw or '', flags=re.I)
    t = re.sub(r'<[^>]+>', ' ', t)
    t = htmllib.unescape(t)
    t = re.sub(r'[ \t\xa0]+', ' ', t)
    t = re.sub(r'\s*\n\s*', '\n', t).strip()
    t = re.sub(r'\n{2,}', '\n', t)
    if len(t) > TEXT_MAX:
        t = t[:TEXT_MAX].rsplit(' ', 1)[0].rstrip(' ,;:-') + ' …'
    return t


def set_standard_description(job):
    """Setzt eine personalisierte Standardbeschreibung für jeden Job."""
    title    = job.get('title', 'diese Stelle')
    company  = job.get('company', 'diesem Unternehmen')
    location = job.get('locations', 'der Schweiz')
    job['description'] = (
        f"Wir haben eine spannende Stelle als {title} bei {company} in {location} für Sie. "
        f"Senden Sie uns eine kurze Anfrage und wir melden uns umgehend mit allen Details "
        f"zu dieser Position bei Ihnen."
    )


def fetch_jobs_for_keyword(keyword, location, seen_urls):
    """Holt alle Jobs für ein einzelnes Keyword über alle verfügbaren Seiten."""
    collected = []

    for page in range(1, PAGES + 1):
        params = {'keywords': keyword, 'location': location, 'pagesize': PAGE_SIZE, 'page': page}
        try:
            r = requests.get(BACKEND_URL, params=params, timeout=60)
            print(f"  [{keyword}] Seite {page} → HTTP {r.status_code}")
            data = r.json()

            if data.get('type') != 'JOBS':
                print(f"  [{keyword}] Seite {page}: type={data.get('type')} – Antwort: {json.dumps(data, ensure_ascii=False)[:500]}")
                ERRORS.append(data)
                break

            jobs = data.get('jobs', [])
            if not jobs:
                break

            for job in jobs:
                url = job.get('url', '')
                # Dieselbe Stelle kommt oft mit verschiedenen Tracking-Links: nach Inhalt entdoppeln.
                key = '|'.join((job.get(k) or '').strip().lower() for k in ('title', 'company', 'locations'))
                if url in seen_urls or key in seen_urls:
                    continue
                seen_urls.add(url)
                seen_urls.add(key)

                entry = {
                    'title':     job.get('title', ''),
                    'company':   job.get('company', ''),
                    'locations': job.get('locations', ''),
                    'date':      job.get('date', ''),
                    'salary':    job.get('salary', ''),
                    'url':       url,
                    'text':      clean_text(job.get('description', '')),
                }
                # Lohn als Zahlen (für "CHF 90'000 – 110'000 pro Jahr")
                for k_src, k_dst in (('salary_min', 'smin'), ('salary_max', 'smax'),
                                     ('salary_type', 'stype'), ('salary_currency_code', 'scur')):
                    if job.get(k_src):
                        entry[k_dst] = job[k_src]
                collected.append(entry)

            print(f"  [{keyword}] Seite {page}: {len(jobs)} Jobs (gesammelt: {len(collected)})")

        except Exception as e:
            print(f"  [{keyword}] Fehler auf Seite {page}: {e}")
            break

    return collected


def fetch_jobs(keywords, location):
    """Holt alle Jobs für eine Liste von Keywords (dedupliziert nach URL)."""
    all_jobs = []
    seen_urls = set()

    for keyword in keywords:
        jobs = fetch_jobs_for_keyword(keyword, location, seen_urls)
        all_jobs.extend(jobs)
        print(f"    → '{keyword}': {len(jobs)} neue Jobs (gesamt: {len(all_jobs)})")

    return all_jobs


def main():
    print(f"Starte Scraper – {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    os.makedirs('data', exist_ok=True)

    all_combined = []
    now_str = datetime.now().strftime('%d.%m.%Y %H:%M')

    for kat in KATEGORIEN:
        print(f"\n=== {kat['name'].upper()} ===")
        jobs = fetch_jobs(kat['keywords'], kat['location'])

        if kat['name'] == 'alle':
            before = len(jobs)
            jobs = filter_jobs(jobs)
            print(f"  Filter: {before} → {len(jobs)} Jobs ({before - len(jobs)} herausgefiltert)")

        print(f"\nGesamt: {len(jobs)} Jobs")
        if not jobs:
            # Liefert die API nichts (z. B. Fehler), die alten Daten behalten,
            # statt die Seite mit "0 Stellen" zu überschreiben.
            print(f"Keine Jobs erhalten – {kat['output']} bleibt unverändert.")
            try:
                with open(kat['output'], encoding='utf-8') as f:
                    old = json.load(f).get('jobs', [])
            except Exception:
                old = []
            if kat['name'] != 'alle':
                all_combined.extend(old)
            continue
        output = {
            'updated': now_str,
            'total':   len(jobs),
            'jobs':    jobs,
        }
        with open(kat['output'], 'w', encoding='utf-8') as f:
            json.dump(output, f, ensure_ascii=False, separators=(',', ':'))  # kompakt: lädt auf dem Handy schneller
        print(f"Gespeichert: {kat['output']}")

        if kat['name'] != 'alle':
            all_combined.extend(jobs)

    if ERRORS:
        print(f"\n⚠️  {len(ERRORS)} Fehlerantworten der Job-API, z. B.: {json.dumps(ERRORS[0], ensure_ascii=False)[:500]}")
    if not all_combined:
        print("Keine Jobs insgesamt – data/jobs.json bleibt unverändert.")
        return

    all_combined = [{k: v for k, v in j.items() if k != 'text'} for j in all_combined]
    combined_path = 'data/jobs.json'
    combined = {
        'updated': now_str,
        'total':   len(all_combined),
        'jobs':    all_combined,
    }
    with open(combined_path, 'w', encoding='utf-8') as f:
        json.dump(combined, f, ensure_ascii=False, separators=(',', ':'))
    print(f"\nKombinierte Datei gespeichert: {combined_path} ({len(all_combined)} Jobs)")


if __name__ == '__main__':
    main()
