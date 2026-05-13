"""Geographic reference data for Brazilian energy sector maps."""

from __future__ import annotations

# ── Brazilian states: lat/lon of capital, region ──────────────────────────────
BR_STATES: dict[str, dict] = {
    "AC": {"name": "Acre",               "lat": -9.97,  "lon": -67.81, "region": "norte"},
    "AL": {"name": "Alagoas",            "lat": -9.67,  "lon": -35.74, "region": "nordeste"},
    "AM": {"name": "Amazonas",           "lat": -3.12,  "lon": -60.02, "region": "norte"},
    "AP": {"name": "Amapá",              "lat":  0.04,  "lon": -51.07, "region": "norte"},
    "BA": {"name": "Bahia",              "lat": -12.97, "lon": -38.50, "region": "nordeste"},
    "CE": {"name": "Ceará",              "lat": -3.73,  "lon": -38.52, "region": "nordeste"},
    "DF": {"name": "Dist. Federal",      "lat": -15.78, "lon": -47.93, "region": "centro_oeste"},
    "ES": {"name": "Espírito Santo",     "lat": -20.32, "lon": -40.34, "region": "sudeste"},
    "GO": {"name": "Goiás",              "lat": -16.69, "lon": -49.25, "region": "centro_oeste"},
    "MA": {"name": "Maranhão",           "lat": -2.53,  "lon": -44.30, "region": "nordeste"},
    "MG": {"name": "Minas Gerais",       "lat": -19.92, "lon": -43.94, "region": "sudeste"},
    "MS": {"name": "Mato Grosso do Sul", "lat": -20.47, "lon": -54.62, "region": "centro_oeste"},
    "MT": {"name": "Mato Grosso",        "lat": -15.60, "lon": -56.10, "region": "centro_oeste"},
    "PA": {"name": "Pará",               "lat": -1.46,  "lon": -48.50, "region": "norte"},
    "PB": {"name": "Paraíba",            "lat": -7.12,  "lon": -34.86, "region": "nordeste"},
    "PE": {"name": "Pernambuco",         "lat": -8.06,  "lon": -34.88, "region": "nordeste"},
    "PI": {"name": "Piauí",              "lat": -5.09,  "lon": -42.80, "region": "nordeste"},
    "PR": {"name": "Paraná",             "lat": -25.43, "lon": -49.27, "region": "sul"},
    "RJ": {"name": "Rio de Janeiro",     "lat": -22.91, "lon": -43.17, "region": "sudeste"},
    "RN": {"name": "Rio Grande do Norte","lat": -5.79,  "lon": -35.21, "region": "nordeste"},
    "RO": {"name": "Rondônia",           "lat": -8.76,  "lon": -63.90, "region": "norte"},
    "RR": {"name": "Roraima",            "lat":  2.82,  "lon": -60.67, "region": "norte"},
    "RS": {"name": "Rio Grande do Sul",  "lat": -30.03, "lon": -51.23, "region": "sul"},
    "SC": {"name": "Santa Catarina",     "lat": -27.60, "lon": -48.55, "region": "sul"},
    "SE": {"name": "Sergipe",            "lat": -10.91, "lon": -37.07, "region": "nordeste"},
    "SP": {"name": "São Paulo",          "lat": -23.55, "lon": -46.63, "region": "sudeste"},
    "TO": {"name": "Tocantins",          "lat": -10.25, "lon": -48.33, "region": "norte"},
}

# State to ONS subsystem mapping
STATE_TO_SUBSYSTEM: dict[str, str] = {
    "SP":"SE","RJ":"SE","MG":"SE","ES":"SE","GO":"SE","DF":"SE","MT":"SE","MS":"SE",
    "PR":"S","SC":"S","RS":"S",
    "BA":"NE","SE":"NE","AL":"NE","PE":"NE","PB":"NE","RN":"NE","CE":"NE","PI":"NE","MA":"NE",
    "PA":"N","AM":"N","AC":"N","RR":"N","RO":"N","AP":"N","TO":"N",
}

# ONS Subsystems: representative lat/lon, name, typical EAR range
ONS_SUBSYSTEMS: dict[str, dict] = {
    "SE": {"name": "Sudeste / Centro-Oeste", "lat": -16.5, "lon": -48.5, "capacity_gw": 78.4},
    "S":  {"name": "Sul",                    "lat": -27.5, "lon": -51.5, "capacity_gw": 26.2},
    "NE": {"name": "Nordeste",               "lat":  -9.5, "lon": -40.0, "capacity_gw": 18.1},
    "N":  {"name": "Norte",                  "lat":  -4.5, "lon": -56.0, "capacity_gw": 14.3},
}

# Major hydropower plants: name, lat, lon, installed MW, subsystem, river
HYDRO_PLANTS: list[dict] = [
    {"name": "Itaipu",          "lat": -25.41, "lon": -54.59, "mw": 14000, "sub": "S",  "river": "Paraná"},
    {"name": "Belo Monte",      "lat":  -3.12, "lon": -51.78, "mw": 11233, "sub": "N",  "river": "Xingu"},
    {"name": "Tucuruí",         "lat":  -3.75, "lon": -49.68, "mw":  8370, "sub": "N",  "river": "Tocantins"},
    {"name": "Jirau",           "lat":  -9.27, "lon": -64.65, "mw":  3750, "sub": "N",  "river": "Madeira"},
    {"name": "Santo Antônio",   "lat":  -8.77, "lon": -63.97, "mw":  3568, "sub": "N",  "river": "Madeira"},
    {"name": "Ilha Solteira",   "lat": -20.42, "lon": -51.34, "mw":  3444, "sub": "SE", "river": "Paraná"},
    {"name": "Paulo Afonso IV", "lat":  -9.40, "lon": -38.22, "mw":  2462, "sub": "NE", "river": "São Francisco"},
    {"name": "Xingó",           "lat":  -9.63, "lon": -38.00, "mw":  3000, "sub": "NE", "river": "São Francisco"},
    {"name": "Sobradinho",      "lat":  -9.45, "lon": -40.83, "mw":  1050, "sub": "NE", "river": "São Francisco"},
    {"name": "Furnas",          "lat": -20.67, "lon": -46.32, "mw":  1316, "sub": "SE", "river": "Grande"},
    {"name": "Serra da Mesa",   "lat": -13.83, "lon": -48.30, "mw":  1275, "sub": "SE", "river": "Tocantins"},
    {"name": "Itumbiara",       "lat": -18.42, "lon": -49.08, "mw":  2082, "sub": "SE", "river": "Paranaíba"},
    {"name": "Emborcação",      "lat": -18.45, "lon": -47.99, "mw":  1192, "sub": "SE", "river": "Paranaíba"},
    {"name": "Lajeado",         "lat": -9.75,  "lon": -48.40, "mw":   902, "sub": "N",  "river": "Tocantins"},
    {"name": "Sinop",           "lat": -11.86, "lon": -55.50, "mw":   400, "sub": "SE", "river": "Teles Pires"},
]

# Major wind farm clusters: lat/lon of centroid, installed GW, primary states
WIND_CLUSTERS: list[dict] = [
    {"name": "Nordeste Costeiro (RN/CE)", "lat":  -5.1, "lon": -36.5, "gw": 12.4, "state": "RN"},
    {"name": "Sertão NE (BA/PI)",         "lat":  -9.8, "lon": -42.0, "gw":  8.7, "state": "BA"},
    {"name": "Litoral CE",                "lat":  -4.0, "lon": -38.0, "gw":  5.2, "state": "CE"},
    {"name": "Sertão PB/PE",              "lat":  -7.5, "lon": -37.5, "gw":  3.8, "state": "PB"},
    {"name": "Sul (RS)",                  "lat": -31.0, "lon": -52.0, "gw":  2.1, "state": "RS"},
    {"name": "Litoral MA",                "lat":  -2.5, "lon": -44.5, "gw":  1.4, "state": "MA"},
]

# Wind resource baseline per state (m/s annual mean at 100m) — climatological reference
WIND_BASELINE_MS: dict[str, float] = {
    "RN":7.8,"CE":7.2,"PI":6.9,"PB":6.8,"BA":6.5,"MA":6.3,"PE":6.1,"SE":5.4,
    "AL":5.3,"RS":5.8,"SC":5.1,"PR":4.8,"SP":4.2,"MG":4.0,"ES":4.1,
    "GO":4.5,"MT":4.2,"MS":4.1,"PA":4.4,"TO":4.3,"AM":3.8,"AC":3.6,
    "RO":3.9,"RR":4.1,"AP":4.5,"DF":4.3,"RJ":4.6,
}

# Major solar plants and regions: lat/lon, installed MWp, state
SOLAR_PLANTS: list[dict] = [
    {"name": "Complexo Nova Olinda",  "lat":  -7.02, "lon": -40.57, "mwp":  292, "state": "PI"},
    {"name": "Complexo Pirapora",     "lat": -17.32, "lon": -44.94, "mwp":  400, "state": "MG"},
    {"name": "Ituverava",             "lat": -14.27, "lon": -40.13, "mwp":  254, "state": "BA"},
    {"name": "Bom Jesus da Lapa",     "lat": -13.25, "lon": -43.42, "mwp":  221, "state": "BA"},
    {"name": "Complexo Juazeiro",     "lat":  -9.41, "lon": -40.51, "mwp":  193, "state": "BA"},
    {"name": "São Gonçalo do Gurguéia","lat": -9.95, "lon": -45.22, "mwp":  170, "state": "PI"},
    {"name": "Coremas-Mãe d'Água",   "lat":  -7.03, "lon": -37.97, "mwp":  152, "state": "PB"},
    {"name": "Nova Aurora (PR)",      "lat": -24.78, "lon": -53.03, "mwp":  140, "state": "PR"},
    {"name": "Lagoa dos Ventos",      "lat":  -8.23, "lon": -41.60, "mwp":  120, "state": "PI"},
    {"name": "CLAP (MG)",             "lat": -21.10, "lon": -45.93, "mwp":  108, "state": "MG"},
]

# Solar irradiation baseline per state (kWh/m²/day GHI annual mean) — climatological
SOLAR_GHI_BASELINE: dict[str, float] = {
    "PI":6.1,"BA":5.9,"PE":5.8,"RN":5.8,"CE":5.8,"PB":5.7,"SE":5.5,"AL":5.5,
    "MA":5.4,"TO":5.4,"GO":5.3,"MT":5.3,"MS":5.2,"MG":5.2,"DF":5.2,
    "RO":4.9,"PA":4.8,"AM":4.6,"SP":4.6,"RJ":4.7,"ES":5.0,"PR":4.5,
    "SC":4.4,"RS":4.4,"AC":4.5,"AP":4.7,"RR":5.0,"AM":4.6,
}

# Major thermal plants: lat/lon, fuel type, installed MW
THERMAL_PLANTS: list[dict] = [
    {"name": "Angra 1 + 2 (Nuclear)", "lat": -23.01, "lon": -44.46, "mw": 1990, "fuel": "nuclear",  "state": "RJ"},
    {"name": "UTE Itaqui (Carvão)",   "lat":  -2.53, "lon": -44.29, "mw": 360,  "fuel": "carvao",   "state": "MA"},
    {"name": "UTE Pecém I/II",        "lat":  -3.53, "lon": -38.82, "mw": 720,  "fuel": "carvao",   "state": "CE"},
    {"name": "UTE Uruguaiana (Gás)",  "lat": -29.75, "lon": -57.09, "mw": 640,  "fuel": "gas",      "state": "RS"},
    {"name": "UTE Três Lagoas",       "lat": -20.75, "lon": -51.70, "mw": 820,  "fuel": "gas",      "state": "MS"},
    {"name": "UTE Porto do Açu",      "lat": -21.82, "lon": -41.00, "mw":1365,  "fuel": "gas",      "state": "RJ"},
    {"name": "UTE Parnaíba (Gás)",    "lat":  -2.90, "lon": -41.80, "mw":1460,  "fuel": "gas",      "state": "MA"},
    {"name": "UTE São Roque (Óleo)",  "lat":  -2.50, "lon": -44.20, "mw": 300,  "fuel": "oleo",     "state": "MA"},
    {"name": "UTE Termopernambuco",   "lat":  -8.24, "lon": -34.88, "mw": 530,  "fuel": "gas",      "state": "PE"},
    {"name": "UTE Norte Capixaba",    "lat": -19.67, "lon": -40.07, "mw": 176,  "fuel": "gas",      "state": "ES"},
    {"name": "UTE Baixada Santista",  "lat": -24.10, "lon": -46.50, "mw": 800,  "fuel": "gas",      "state": "SP"},
    {"name": "UTE Jurupari (Óleo)",   "lat":  -0.13, "lon": -50.40, "mw": 120,  "fuel": "oleo",     "state": "PA"},
]

# Biomass / cane sugar production regions (major centers)
BIOMASS_REGIONS: list[dict] = [
    {"name": "Ribeirão Preto (SP)",  "lat": -21.18, "lon": -47.81, "rel_prod": 1.0, "state": "SP"},
    {"name": "Triângulo Mineiro",    "lat": -19.00, "lon": -47.50, "rel_prod": 0.7, "state": "MG"},
    {"name": "Interior SP (Araçatuba)","lat":-21.20,"lon": -50.40, "rel_prod": 0.8, "state": "SP"},
    {"name": "Goiás Central",        "lat": -17.60, "lon": -49.30, "rel_prod": 0.6, "state": "GO"},
    {"name": "MS (Dourados)",        "lat": -22.22, "lon": -54.81, "rel_prod": 0.5, "state": "MS"},
    {"name": "Interior NE (AL/PE)",  "lat":  -9.20, "lon": -36.50, "rel_prod": 0.4, "state": "AL"},
    {"name": "Paraná Central",       "lat": -23.50, "lon": -51.50, "rel_prod": 0.4, "state": "PR"},
]

# Regional climate baselines used when real API data is unavailable
# Values are long-term annual means
REGION_PRECIP_BASELINE_MM: dict[str, float] = {
    "norte": 220.0, "nordeste": 60.0, "sudeste": 95.0,
    "sul": 130.0, "centro_oeste": 110.0,
}

REGION_TEMP_BASELINE_C: dict[str, float] = {
    "norte": 27.5, "nordeste": 28.5, "sudeste": 22.0,
    "sul": 17.5, "centro_oeste": 25.0,
}

# Hydrological basins (simplified bounding centroids for map plotting)
HYDRO_BASINS: list[dict] = [
    {"name": "Bacia Amazônica",      "lat":  -4.0, "lon": -60.0, "area_km2": 3870000, "region": "norte"},
    {"name": "Bacia do Paraná",      "lat": -22.0, "lon": -52.0, "area_km2":  891000, "region": "sudeste"},
    {"name": "Bacia do São Francisco","lat": -10.0, "lon": -42.0, "area_km2":  638000, "region": "nordeste"},
    {"name": "Bacia do Tocantins",   "lat":  -8.0, "lon": -48.5, "area_km2":  757000, "region": "norte"},
    {"name": "Bacia do Uruguai",     "lat": -28.5, "lon": -53.0, "area_km2":  177000, "region": "sul"},
    {"name": "Bacia Atlântico NE",   "lat":  -7.0, "lon": -36.0, "area_km2":  287000, "region": "nordeste"},
    {"name": "Bacia Paraguai",       "lat": -17.0, "lon": -57.0, "area_km2":  363000, "region": "centro_oeste"},
]


def get_states_by_region(region: str) -> list[str]:
    """Returns list of state codes for the given region."""
    return [code for code, info in BR_STATES.items() if info["region"] == region]


def get_state_subsystem(state_code: str) -> str:
    """Returns ONS subsystem for a state."""
    return STATE_TO_SUBSYSTEM.get(state_code, "SE")
