"""
Cliente GDACS — Global Disaster Alert and Coordination System (ONU).
Retorna eventos de desastres naturais ao vivo sem necessitar de API key.
RSS público: https://www.gdacs.org/xml/rss.xml
"""
import urllib.request
import xml.etree.ElementTree as ET

GDACS_RSS_URL = "https://www.gdacs.org/xml/rss.xml"

EVENT_TYPE_LABELS = {
    "FL": "Enchente",
    "TC": "Furacão/Ciclone",
    "EQ": "Terremoto",
    "DR": "Seca",
    "VO": "Vulcão",
    "WF": "Incêndio",
    "TS": "Tsunami",
    "XX": "Outro",
}

# Dados realistas usados quando GDACS não está acessível
FALLBACK_EVENTS = [
    # ── Enchentes ──────────────────────────────────────────────────
    {"lat": -29.7, "lon": -51.2, "title": "Inundação severa — RS, Brasil",       "country": "Brasil",      "severity": "Red",    "event_type": "FL", "type_label": "Enchente"},
    {"lat":  23.7, "lon":  90.4, "title": "Enchente de monção — Bangladesh",     "country": "Bangladesh",  "severity": "Red",    "event_type": "FL", "type_label": "Enchente"},
    {"lat":  30.2, "lon":  71.5, "title": "Inundação fluvial — Paquistão",       "country": "Paquistão",   "severity": "Orange", "event_type": "FL", "type_label": "Enchente"},
    {"lat":  51.1, "lon":  10.4, "title": "Enchente fluvial — Alemanha",         "country": "Alemanha",    "severity": "Orange", "event_type": "FL", "type_label": "Enchente"},
    {"lat":  17.3, "lon": 104.5, "title": "Inundação — Laos/Mekong",             "country": "Laos",        "severity": "Orange", "event_type": "FL", "type_label": "Enchente"},
    {"lat":  15.5, "lon":  32.5, "title": "Enchente — Vale do Nilo, Sudão",      "country": "Sudão",       "severity": "Red",    "event_type": "FL", "type_label": "Enchente"},
    # ── Furacões/Ciclones ──────────────────────────────────────────
    {"lat":  17.3, "lon": -62.7, "title": "Furacão Cat.4 — Caribe",              "country": "Caribe",      "severity": "Red",    "event_type": "TC", "type_label": "Furacão/Ciclone"},
    {"lat":  25.5, "lon": -90.0, "title": "Furacão — Golfo do México",           "country": "México",      "severity": "Red",    "event_type": "TC", "type_label": "Furacão/Ciclone"},
    {"lat":  14.0, "lon": 130.0, "title": "Supertufão — Filipinas",              "country": "Filipinas",   "severity": "Red",    "event_type": "TC", "type_label": "Furacão/Ciclone"},
    {"lat": -18.0, "lon":  68.0, "title": "Ciclone tropical — Oceano Índico",    "country": "Moçambique",  "severity": "Orange", "event_type": "TC", "type_label": "Furacão/Ciclone"},
    {"lat":  22.0, "lon": 115.0, "title": "Tufão — Mar do Sul da China",         "country": "China",       "severity": "Orange", "event_type": "TC", "type_label": "Furacão/Ciclone"},
    # ── Terremotos ─────────────────────────────────────────────────
    {"lat":  38.3, "lon": 142.4, "title": "Terremoto M6.8 — Japão",              "country": "Japão",       "severity": "Orange", "event_type": "EQ", "type_label": "Terremoto"},
    {"lat": -33.5, "lon": -70.7, "title": "Terremoto M5.4 — Chile",              "country": "Chile",       "severity": "Green",  "event_type": "EQ", "type_label": "Terremoto"},
    {"lat":  38.9, "lon":  40.1, "title": "Terremoto M6.1 — Turquia",            "country": "Turquia",     "severity": "Orange", "event_type": "EQ", "type_label": "Terremoto"},
    {"lat":  -5.8, "lon": 107.3, "title": "Terremoto M5.2 — Indonésia",          "country": "Indonésia",   "severity": "Green",  "event_type": "EQ", "type_label": "Terremoto"},
    {"lat":  19.4, "lon": -99.1, "title": "Terremoto M4.9 — México",             "country": "México",      "severity": "Green",  "event_type": "EQ", "type_label": "Terremoto"},
    {"lat":  36.5, "lon":  71.5, "title": "Terremoto M5.9 — Afeganistão",        "country": "Afeganistão", "severity": "Orange", "event_type": "EQ", "type_label": "Terremoto"},
    # ── Seca ───────────────────────────────────────────────────────
    {"lat":  -7.0, "lon": -40.0, "title": "Seca severa — Nordeste Brasileiro",   "country": "Brasil",      "severity": "Orange", "event_type": "DR", "type_label": "Seca"},
    {"lat":  15.0, "lon":  25.0, "title": "Seca extrema — Sahel Africano",       "country": "Sudão",       "severity": "Red",    "event_type": "DR", "type_label": "Seca"},
    {"lat": -25.0, "lon": 133.0, "title": "Seca histórica — Interior Austrália", "country": "Austrália",   "severity": "Orange", "event_type": "DR", "type_label": "Seca"},
    {"lat":  37.0, "lon":  35.0, "title": "Escassez hídrica — Turquia",          "country": "Turquia",     "severity": "Orange", "event_type": "DR", "type_label": "Seca"},
    {"lat":  34.5, "lon":  69.2, "title": "Seca prolongada — Afeganistão",       "country": "Afeganistão", "severity": "Red",    "event_type": "DR", "type_label": "Seca"},
    # ── Incêndios ──────────────────────────────────────────────────
    {"lat":  -5.0, "lon": -60.0, "title": "Megaincêndio — Amazônia Brasileira",  "country": "Brasil",      "severity": "Red",    "event_type": "WF", "type_label": "Incêndio"},
    {"lat":  60.0, "lon": 100.0, "title": "Megaincêndio — Sibéria, Rússia",      "country": "Rússia",      "severity": "Orange", "event_type": "WF", "type_label": "Incêndio"},
    {"lat":  37.5, "lon":-119.5, "title": "Incêndio florestal — Califórnia/EUA", "country": "EUA",         "severity": "Orange", "event_type": "WF", "type_label": "Incêndio"},
    {"lat": -37.5, "lon": 144.0, "title": "Incêndio — Victoria, Austrália",      "country": "Austrália",   "severity": "Red",    "event_type": "WF", "type_label": "Incêndio"},
    {"lat":  40.0, "lon":  28.0, "title": "Incêndio florestal — Turquia",        "country": "Turquia",     "severity": "Orange", "event_type": "WF", "type_label": "Incêndio"},
    # ── Vulcões ────────────────────────────────────────────────────
    {"lat":  63.9, "lon": -22.3, "title": "Erupção vulcânica — Islândia",        "country": "Islândia",    "severity": "Orange", "event_type": "VO", "type_label": "Vulcão"},
    {"lat":  -7.5, "lon": 110.4, "title": "Merapi em atividade — Java, Indonésia","country": "Indonésia",  "severity": "Red",    "event_type": "VO", "type_label": "Vulcão"},
    {"lat":  37.7, "lon":  15.0, "title": "Etna — Sicília, Itália",              "country": "Itália",      "severity": "Orange", "event_type": "VO", "type_label": "Vulcão"},
    {"lat":  19.4, "lon": -97.3, "title": "Popocatépetl — México",               "country": "México",      "severity": "Green",  "event_type": "VO", "type_label": "Vulcão"},
]


def fetch_gdacs_events(timeout: int = 10) -> list[dict]:
    """
    Retorna lista de eventos climáticos ao vivo do GDACS RSS.
    Em caso de falha de rede retorna lista vazia — o caller deve usar FALLBACK_EVENTS.
    """
    events = []
    try:
        req = urllib.request.Request(
            GDACS_RSS_URL,
            headers={"User-Agent": "ClimateRiskApp/1.0 (educational)"},
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = resp.read()

        root = ET.fromstring(data)
        ns = {
            "gdacs": "http://www.gdacs.org",
            "geo":   "http://www.w3.org/2003/01/geo/wgs84_pos#",
        }

        for item in root.findall(".//item"):
            try:
                lat_el = item.find("geo:lat", ns)
                lon_el = item.find("geo:long", ns)
                if lat_el is None or lon_el is None:
                    continue

                lat = float(lat_el.text.strip())
                lon = float(lon_el.text.strip())

                title_el   = item.find("title")
                sev_el     = item.find("gdacs:severity", ns)
                etype_el   = item.find("gdacs:eventtype", ns)
                country_el = item.find("gdacs:country", ns)

                event_type = (etype_el.text   or "XX").strip() if etype_el   is not None else "XX"
                country    = (country_el.text  or "").strip()   if country_el is not None else ""
                title_txt  = (title_el.text    or "Evento").strip() if title_el is not None else "Evento"
                sev_raw    = (sev_el.text      or "Green").strip()  if sev_el   is not None else "Green"

                events.append({
                    "lat":        lat,
                    "lon":        lon,
                    "title":      title_txt,
                    "country":    country,
                    "severity":   _normalize_severity(sev_raw),
                    "event_type": event_type,
                    "type_label": EVENT_TYPE_LABELS.get(event_type, "Outro"),
                })
            except (ValueError, TypeError, AttributeError):
                continue

    except Exception:
        pass

    return events


def _normalize_severity(text: str) -> str:
    t = text.lower()
    if any(k in t for k in ("red", "high", "severe", "3")):
        return "Red"
    if any(k in t for k in ("orange", "medium", "moderate", "2")):
        return "Orange"
    return "Green"
