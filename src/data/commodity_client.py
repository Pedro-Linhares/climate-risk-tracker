"""
Preços de commodities relevantes para o setor elétrico brasileiro.

Fonte: Yahoo Finance via yfinance (atualização em tempo real / diferido 15 min).
Fallback: valores de referência estáticos quando a API não está disponível.

Mapeamento subsetor → commodities relevantes:
  solar         → Prata, Cobre, Alumínio  (silício: sem ticker listado)
  eolica        → Cobre, Alumínio
  termoeletrica → Gás Natural
  biomassa      → Açúcar #11 (proxy cana-de-açúcar)
  nuclear       → Urânio (via ETF URA como proxy)
  linhas_at     → Cobre, Alumínio
  subestacoes   → Cobre, Alumínio
  interligacoes → Cobre, Alumínio
  obras_rap     → Cobre, Alumínio
  qualidade_op  → Cobre, Alumínio
  perdas        → Cobre, Alumínio
  redes_geo     → Cobre
  mmgd          → Prata, Cobre
  hidreletrica  → (sem commodities relevantes — insumo é água)
"""

from __future__ import annotations

from datetime import datetime

# ── Definição de commodities por subsetor ─────────────────────────────────────

SUBSECTOR_COMMODITIES: dict[str, list[dict]] = {
    "solar": [
        {
            "name": "Prata",
            "ticker": "SI=F",
            "unit": "USD/oz",
            "emoji": "🪙",
            "note": "~20 g por painel — pasta condutora das células",
        },
        {
            "name": "Cobre",
            "ticker": "HG=F",
            "unit": "USD/lb",
            "emoji": "🟤",
            "note": "Cabeamento CC/CA e inversores",
        },
        {
            "name": "Alumínio",
            "ticker": "ALI=F",
            "unit": "USD/t",
            "emoji": "⬜",
            "note": "Estrutura e moldura dos painéis",
        },
        {
            "name": "Silício*",
            "ticker": None,
            "unit": "USD/kg",
            "emoji": "🔬",
            "note": "Polissílicio grau solar — sem ticker listado em bolsa",
        },
    ],
    "eolica": [
        {
            "name": "Cobre",
            "ticker": "HG=F",
            "unit": "USD/lb",
            "emoji": "🟤",
            "note": "Enrolamentos do gerador e cabos de exportação",
        },
        {
            "name": "Alumínio",
            "ticker": "ALI=F",
            "unit": "USD/t",
            "emoji": "⬜",
            "note": "Nacelle, cubo e cabos de transmissão",
        },
    ],
    "termoeletrica": [
        {
            "name": "Gás Natural",
            "ticker": "NG=F",
            "unit": "USD/MMBtu",
            "emoji": "🔥",
            "note": "Henry Hub — combustível principal das UTEs a gás",
        },
    ],
    "biomassa": [
        {
            "name": "Açúcar #11",
            "ticker": "SB=F",
            "unit": "¢/lb",
            "emoji": "🌿",
            "note": "ICE Sugar #11 — proxy do preço da cana-de-açúcar",
        },
    ],
    "nuclear": [
        {
            "name": "Urânio (ETF)",
            "ticker": "URA",
            "unit": "USD",
            "emoji": "☢️",
            "note": "Global X Uranium ETF — proxy do preço do U₃O₈",
        },
    ],
    # Transmissão
    "linhas_at": [
        {
            "name": "Cobre",
            "ticker": "HG=F",
            "unit": "USD/lb",
            "emoji": "🟤",
            "note": "Condutores ACSR e cabos de alta tensão",
        },
        {
            "name": "Alumínio",
            "ticker": "ALI=F",
            "unit": "USD/t",
            "emoji": "⬜",
            "note": "Condutores aéreos de alumínio com alma de aço",
        },
    ],
    "subestacoes": [
        {
            "name": "Cobre",
            "ticker": "HG=F",
            "unit": "USD/lb",
            "emoji": "🟤",
            "note": "Barramentos, chaves e cabos de subestação",
        },
        {
            "name": "Alumínio",
            "ticker": "ALI=F",
            "unit": "USD/t",
            "emoji": "⬜",
            "note": "Estruturas metálicas e barramentos",
        },
    ],
    "interligacoes": [
        {
            "name": "Cobre",
            "ticker": "HG=F",
            "unit": "USD/lb",
            "emoji": "🟤",
            "note": "Cabos dos sistemas de interligação regional",
        },
        {
            "name": "Alumínio",
            "ticker": "ALI=F",
            "unit": "USD/t",
            "emoji": "⬜",
            "note": "Condutores dos elos HVDC",
        },
    ],
    "obras_rap": [
        {
            "name": "Cobre",
            "ticker": "HG=F",
            "unit": "USD/lb",
            "emoji": "🟤",
            "note": "Cabos e condutores de obras de transmissão",
        },
        {
            "name": "Alumínio",
            "ticker": "ALI=F",
            "unit": "USD/t",
            "emoji": "⬜",
            "note": "Condutores aéreos — insumo principal das obras",
        },
    ],
    # Distribuição
    "qualidade_op": [
        {
            "name": "Cobre",
            "ticker": "HG=F",
            "unit": "USD/lb",
            "emoji": "🟤",
            "note": "Cabos da rede de distribuição urbana",
        },
        {
            "name": "Alumínio",
            "ticker": "ALI=F",
            "unit": "USD/t",
            "emoji": "⬜",
            "note": "Condutores aéreos e transformadores",
        },
    ],
    "perdas": [
        {
            "name": "Cobre",
            "ticker": "HG=F",
            "unit": "USD/lb",
            "emoji": "🟤",
            "note": "Condutores da rede — impacto direto nas perdas técnicas",
        },
        {
            "name": "Alumínio",
            "ticker": "ALI=F",
            "unit": "USD/t",
            "emoji": "⬜",
            "note": "Condutores aéreos de distribuição",
        },
    ],
    "redes_geo": [
        {
            "name": "Cobre",
            "ticker": "HG=F",
            "unit": "USD/lb",
            "emoji": "🟤",
            "note": "Cabeamento subterrâneo e aéreo da rede",
        },
        {
            "name": "Alumínio",
            "ticker": "ALI=F",
            "unit": "USD/t",
            "emoji": "⬜",
            "note": "Condutores e estruturas da rede de distribuição",
        },
    ],
    "mmgd": [
        {
            "name": "Prata",
            "ticker": "SI=F",
            "unit": "USD/oz",
            "emoji": "🪙",
            "note": "Células solares da geração distribuída (GD)",
        },
        {
            "name": "Cobre",
            "ticker": "HG=F",
            "unit": "USD/lb",
            "emoji": "🟤",
            "note": "Sistemas de conexão e inversores de GD",
        },
    ],
    # Hidreletrica: insumo é água (não negociada em bolsa)
    "hidreletrica": [],
}

# ── Fallback (valores de referência recentes) ─────────────────────────────────
# Atualizados em mai/2026 — substituídos automaticamente quando a API responde.

_FALLBACK: dict[str, dict] = {
    "SI=F":  {"price": 32.80,  "change_pct": 0.0, "currency": "USD/oz"},
    "HG=F":  {"price": 4.52,   "change_pct": 0.0, "currency": "USD/lb"},
    "ALI=F": {"price": 2520.0, "change_pct": 0.0, "currency": "USD/t"},
    "NG=F":  {"price": 2.45,   "change_pct": 0.0, "currency": "USD/MMBtu"},
    "SB=F":  {"price": 18.30,  "change_pct": 0.0, "currency": "¢/lb"},
    "URA":   {"price": 28.50,  "change_pct": 0.0, "currency": "USD"},
}

# Cache em memória (por sessão) — TTL 15 min
_cache: dict[str, dict] = {}
_cache_ts: dict[str, datetime] = {}
_CACHE_TTL_SECONDS = 900  # 15 min


def get_commodity_prices(tickers: list[str]) -> dict[str, dict]:
    """
    Retorna dict {ticker: {price, change_pct, currency, updated_at, source}}.

    Tickers sem mercado listado (ticker=None) são ignorados.
    Usa cache em memória de 15 minutos para evitar requisições repetidas.
    """
    now = datetime.now()
    needed = []
    result: dict[str, dict] = {}

    for ticker in tickers:
        if ticker is None:
            continue
        cached_at = _cache_ts.get(ticker)
        if cached_at and (now - cached_at).total_seconds() < _CACHE_TTL_SECONDS:
            result[ticker] = _cache[ticker]
        else:
            needed.append(ticker)

    if needed:
        fetched = _fetch_via_yfinance(needed)
        for ticker, data in fetched.items():
            _cache[ticker] = data
            _cache_ts[ticker] = now
            result[ticker] = data

    return result


def _fetch_via_yfinance(tickers: list[str]) -> dict[str, dict]:
    """Baixa preços via yfinance. Retorna fallback em caso de falha."""
    try:
        import yfinance as yf
        raw = yf.download(
            tickers,
            period="5d",
            interval="1d",
            auto_adjust=True,
            progress=False,
            threads=True,
        )
        closes = raw.get("Close") if "Close" in raw.columns.get_level_values(0) else raw

        result: dict[str, dict] = {}
        for ticker in tickers:
            try:
                series = closes[ticker].dropna()
                if len(series) < 1:
                    raise ValueError("empty")
                last_price  = float(series.iloc[-1])
                prev_price  = float(series.iloc[-2]) if len(series) > 1 else last_price
                change_pct  = (last_price - prev_price) / prev_price * 100 if prev_price else 0.0
                fb = _FALLBACK.get(ticker, {})
                result[ticker] = {
                    "price":      round(last_price, 4),
                    "change_pct": round(change_pct, 2),
                    "currency":   fb.get("currency", "USD"),
                    "updated_at": series.index[-1].strftime("%d/%m/%Y"),
                    "source":     "Yahoo Finance",
                    "is_fallback": False,
                }
            except Exception:
                result[ticker] = _make_fallback(ticker)
        return result
    except Exception:
        return {t: _make_fallback(t) for t in tickers}


def _make_fallback(ticker: str) -> dict:
    fb = _FALLBACK.get(ticker, {"price": 0.0, "change_pct": 0.0, "currency": "USD"})
    return {
        "price":      fb["price"],
        "change_pct": fb["change_pct"],
        "currency":   fb.get("currency", "USD"),
        "updated_at": "referência",
        "source":     "Valor de referência (API indisponível)",
        "is_fallback": True,
    }


def get_commodities_for_subsector(subsector_id: str) -> list[dict]:
    """
    Retorna lista de commodities relevantes para o subsetor, com preços preenchidos.

    Cada item: {name, ticker, unit, emoji, note, price, change_pct, currency,
                updated_at, source, is_fallback}
    """
    specs = SUBSECTOR_COMMODITIES.get(subsector_id, [])
    if not specs:
        return []

    tickers = [s["ticker"] for s in specs if s.get("ticker")]
    prices  = get_commodity_prices(tickers) if tickers else {}

    result = []
    for spec in specs:
        ticker = spec.get("ticker")
        if ticker and ticker in prices:
            item = {**spec, **prices[ticker]}
        else:
            # Commodity sem ticker listado (ex: silício)
            item = {
                **spec,
                "price":      None,
                "change_pct": None,
                "currency":   spec.get("unit", "—"),
                "updated_at": "—",
                "source":     "Sem ticker listado em bolsa",
                "is_fallback": True,
            }
        result.append(item)
    return result
