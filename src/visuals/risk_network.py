"""
Grafo de rede interativo das variáveis de risco climático.

Usa pyvis (vis.js embutido) — sem CDN, 100% self-contained.
Comportamento Obsidian: clicar num nó destaca ele + vizinhos diretos.

Instalar: pip install pyvis
"""

from __future__ import annotations
import json
import re

from config.theme import COLORS

# ── Paleta por tipo ──────────────────────────────────────────────────────────

TYPE_COLOR: dict[str, str] = {
    "macro":       "#4FC3F7",
    "fisico":      "#FF7043",
    "operacional": "#66BB6A",
    "mercado":     "#FFCA28",
    "financeiro":  "#AB47BC",
    "transicao":   "#26C6DA",
}

TYPE_LABEL: dict[str, str] = {
    "macro":       "Macro Climático",
    "fisico":      "Risco Físico",
    "operacional": "Operacional",
    "mercado":     "Mercado / Comercial",
    "financeiro":  "Financeiro / Crédito",
    "transicao":   "Risco de Transição",
}

# ── Nós ──────────────────────────────────────────────────────────────────────

NODES: dict[str, dict] = {
    # Macro climático
    "enso":            {"label": "ENSO\nEl Niño/La Niña", "type": "macro",
                        "subsectors": ["all"],
                        "desc": "Altera padrões de chuva, seca e temperatura no Brasil inteiro",
                        "metric": "Índice ONI, anomalia de TSM no Pacífico"},
    "tsm":             {"label": "Temperatura\ndo Oceano", "type": "macro",
                        "subsectors": ["all"],
                        "desc": "Memória térmica oceânica — antecipa mudanças de chuva e calor",
                        "metric": "Anomalia de TSM (°C)"},
    "sazonalidade":    {"label": "Sazonalidade\nChuvosa/Seca", "type": "macro",
                        "subsectors": ["hidreletrica", "biomassa"],
                        "desc": "Período mais seco ou úmido que o normal histórico",
                        "metric": "Chuva acumulada vs normal climatológica"},
    "bloqueio_atm":    {"label": "Bloqueio\nAtmosférico", "type": "macro",
                        "subsectors": ["hidreletrica", "termoeletrica"],
                        "desc": "Associado a ondas de calor, seca e redução de chuvas no Centro-Sul",
                        "metric": "Dias consecutivos com alta pressão e baixa chuva"},
    "anomalia_cli":    {"label": "Anomalia\nClimática", "type": "macro",
                        "subsectors": ["all"],
                        "desc": "Valor observado menos média histórica — sinaliza evento fora do padrão",
                        "metric": "Percentil 90/95/99 para extremos"},
    # Risco Físico
    "precipitacao":    {"label": "Precipitação\n/ Seca", "type": "fisico",
                        "subsectors": ["hidreletrica", "biomassa"],
                        "desc": "Déficit de chuva reduz ENA, reservatórios e biomassa disponível",
                        "metric": "mm, % da média, SPI/SPEI, anomalia"},
    "temperatura_max": {"label": "Temperatura\nMáxima / Calor", "type": "fisico",
                        "subsectors": ["solar", "termoeletrica", "nuclear"],
                        "desc": "Reduz eficiência de painéis; eleva demanda e aciona despacho térmico",
                        "metric": "°C, nº dias acima de limiar"},
    "vento":           {"label": "Vento /\nRajadas", "type": "fisico",
                        "subsectors": ["eolica"],
                        "desc": "Principal determinante da geração eólica; rajadas extremas danificam rede",
                        "metric": "m/s, km/h, W/m², anomalia"},
    "irradiacao":      {"label": "Irradiação\nSolar", "type": "fisico",
                        "subsectors": ["solar"],
                        "desc": "Determina a geração fotovoltaica; anomalia sinaliza perda de recurso",
                        "metric": "kWh/m²/dia, anomalia"},
    "queimadas":       {"label": "Queimadas /\nFocos de Calor", "type": "fisico",
                        "subsectors": ["biomassa"],
                        "desc": "Afeta oferta de biomassa, logística e risco operacional de redes",
                        "metric": "nº focos, área queimada, distância da rede"},
    "cheias":          {"label": "Cheias /\nAlagamentos", "type": "fisico",
                        "subsectors": ["hidreletrica"],
                        "desc": "Vazão acima do limite gera vertimento, restrições e risco operacional",
                        "metric": "vazão acima de limiar, nº eventos"},
    "nuvens":          {"label": "Cobertura\nde Nuvens", "type": "fisico",
                        "subsectors": ["solar"],
                        "desc": "Reduz geração solar no curto prazo; nebulosidade pressiona performance ratio",
                        "metric": "%, índice de nebulosidade"},
    "seca_hidro":      {"label": "Seca\nHidrológica", "type": "fisico",
                        "subsectors": ["hidreletrica"],
                        "desc": "ENA abaixo da MLT pressiona GSF, PLD e aciona despacho das térmicas",
                        "metric": "SPI/SPEI, déficit de chuva, ENA abaixo da média"},
    "disponib_hidrica":{"label": "Disponib.\nHídrica", "type": "fisico",
                        "subsectors": ["termoeletrica", "nuclear"],
                        "desc": "Pode limitar operação de termelétricas e nucleares em períodos secos",
                        "metric": "vazão, temperatura da água, restrição"},
    # Operacional
    "ena":             {"label": "ENA /\nAfluência", "type": "operacional",
                        "subsectors": ["hidreletrica"],
                        "desc": "MWmed — disponibilidade hídrica para geração; base do planejamento ONS",
                        "metric": "MWmed, % da MLT"},
    "ear":             {"label": "EAR /\nReservatórios", "type": "operacional",
                        "subsectors": ["hidreletrica"],
                        "desc": "% MWmês — segurança energética e capacidade futura de geração",
                        "metric": "%, MWmês"},
    "gsf":             {"label": "GSF /\nMRE", "type": "operacional",
                        "subsectors": ["hidreletrica"],
                        "desc": "Risco hidrológico no MRE — afeta exposição spot e receita",
                        "metric": "ENA verificada / ENA garantia física (% MLT)"},
    "vertimento":      {"label": "Vertimento", "type": "operacional",
                        "subsectors": ["hidreletrica"],
                        "desc": "Energia vertida sem geração — perda de recurso hídrico e receita",
                        "metric": "Mm³, energia vertida turbinável (MWmed)"},
    "geracao_eolica":  {"label": "Geração\nEólica", "type": "operacional",
                        "subsectors": ["eolica"],
                        "desc": "TWh gerados por fonte eólica; sazonalidade alta no Nordeste (set–fev)",
                        "metric": "TWh, MWmed"},
    "geracao_solar":   {"label": "Geração\nSolar", "type": "operacional",
                        "subsectors": ["solar"],
                        "desc": "TWh gerados por fonte fotovoltaica; cresce com expansão da MMGD",
                        "metric": "TWh, MWmed"},
    "fator_cap":       {"label": "Fator de\nCapacidade", "type": "operacional",
                        "subsectors": ["eolica", "solar", "nuclear"],
                        "desc": "Eficiência relativa à capacidade instalada — mede qualidade do recurso",
                        "metric": "%"},
    "despacho":        {"label": "Despacho\nTérmico", "type": "operacional",
                        "subsectors": ["termoeletrica"],
                        "desc": "Geração acionada por desequilíbrio hídrico; eleva custo sistêmico e PLD",
                        "metric": "MWmed, % do total gerado"},
    "disponib_bio":    {"label": "Disponib.\nBiomassa", "type": "operacional",
                        "subsectors": ["biomassa"],
                        "desc": "Safra de cana e material disponível para cogeração",
                        "metric": "t/ha, variação anual"},
    # Mercado
    "pld":             {"label": "PLD /\nPreço de Energia", "type": "mercado",
                        "subsectors": ["all"],
                        "desc": "R$/MWh — preço no mercado de curto prazo; sobe com seca e aciona térmicas",
                        "metric": "R$/MWh por submercado"},
    "receita":         {"label": "Receita\nOperacional", "type": "mercado",
                        "subsectors": ["all"],
                        "desc": "Exposição ao PLD spot + contratos; afetada por volume e preço",
                        "metric": "R$ milhões"},
    "cvu":             {"label": "CVU /\nCusto Variável", "type": "mercado",
                        "subsectors": ["termoeletrica"],
                        "desc": "R$/MWh — custo de operação das térmicas; inclui combustível e carbono",
                        "metric": "R$/MWh"},
    # Financeiro
    "ebitda":          {"label": "EBITDA /\nMargem", "type": "financeiro",
                        "subsectors": ["all"],
                        "desc": "Resultado operacional antes de juros, impostos, depreciação e amortização",
                        "metric": "R$ milhões, %"},
    "divida_ebitda":   {"label": "Dívida /\nEBITDA", "type": "financeiro",
                        "subsectors": ["all"],
                        "desc": "Alavancagem financeira — mede capacidade de pagamento pela operação",
                        "metric": "x (vezes)"},
    "dscr":            {"label": "ICSD /\nDSCR", "type": "financeiro",
                        "subsectors": ["all"],
                        "desc": "Índice de Cobertura do Serviço da Dívida — referência: DSCR > 1,2x",
                        "metric": "x (vezes)"},
    # Transição
    "emissoes_co2":    {"label": "Emissões\nde CO₂", "type": "transicao",
                        "subsectors": ["termoeletrica", "biomassa"],
                        "desc": "Exposição regulatória, financiamento verde e pressão reputacional",
                        "metric": "tCO₂e/MWh, kgCO₂e/MWh"},
    "preco_carbono":   {"label": "Preço de\nCarbono", "type": "transicao",
                        "subsectors": ["termoeletrica"],
                        "desc": "Pressiona custos de térmicas e ativos intensivos em carbono",
                        "metric": "R$/tCO₂e ou US$/tCO₂e"},
    "mmgd":            {"label": "MMGD /\nGD Solar", "type": "transicao",
                        "subsectors": ["solar"],
                        "desc": "Micro e minigeração distribuída; altera fluxo de energia na rede",
                        "metric": "MW, GW"},
    "mix_renovavel":   {"label": "Mix\nRenovável", "type": "transicao",
                        "subsectors": ["all"],
                        "desc": "% de fontes renováveis no portfólio; alinhamento à transição energética",
                        "metric": "% do mix de geração"},
}

# ── Arestas ──────────────────────────────────────────────────────────────────

EDGES: list[tuple[str, str]] = [
    # Macro → Físico
    ("enso", "precipitacao"), ("enso", "temperatura_max"), ("enso", "queimadas"), ("enso", "vento"),
    ("tsm", "precipitacao"), ("tsm", "temperatura_max"),
    ("sazonalidade", "precipitacao"), ("sazonalidade", "disponib_bio"),
    ("bloqueio_atm", "seca_hidro"), ("bloqueio_atm", "temperatura_max"),
    ("anomalia_cli", "precipitacao"), ("anomalia_cli", "temperatura_max"), ("anomalia_cli", "vento"),
    # Físico → Físico
    ("precipitacao", "seca_hidro"), ("precipitacao", "cheias"),
    # Físico → Operacional
    ("precipitacao", "ena"), ("precipitacao", "ear"),
    ("seca_hidro", "ena"), ("seca_hidro", "despacho"),
    ("cheias", "vertimento"), ("cheias", "gsf"),
    ("ena", "gsf"), ("ena", "ear"),
    ("ear", "gsf"), ("ear", "vertimento"),
    ("vento", "geracao_eolica"), ("vento", "fator_cap"),
    ("irradiacao", "geracao_solar"), ("irradiacao", "fator_cap"),
    ("nuvens", "geracao_solar"),
    ("temperatura_max", "geracao_solar"), ("temperatura_max", "despacho"), ("temperatura_max", "disponib_hidrica"),
    ("queimadas", "disponib_bio"),
    ("disponib_hidrica", "despacho"),
    # Operacional → Mercado
    ("ena", "pld"), ("gsf", "pld"), ("gsf", "receita"), ("vertimento", "receita"),
    ("geracao_eolica", "receita"), ("geracao_solar", "receita"), ("fator_cap", "receita"),
    ("despacho", "pld"), ("despacho", "cvu"), ("disponib_bio", "receita"),
    # Mercado → Financeiro
    ("pld", "receita"), ("receita", "ebitda"), ("cvu", "ebitda"),
    ("ebitda", "divida_ebitda"), ("ebitda", "dscr"),
    # Transição
    ("emissoes_co2", "preco_carbono"), ("preco_carbono", "cvu"), ("preco_carbono", "ebitda"),
    ("mmgd", "receita"), ("mix_renovavel", "pld"), ("mix_renovavel", "ebitda"),
]


# ── Geração do HTML ───────────────────────────────────────────────────────────

def build_risk_network_html(subsector_id: str | None = None) -> str:
    """
    Gera HTML self-contained com vis.js embutido.
    Não depende de CDN — funciona offline no QWebEngineView.
    """
    bg        = COLORS["bg_secondary"]
    bg_pri    = COLORS["bg_primary"]
    txt_pri   = COLORS["text_primary"]
    txt_muted = COLORS["text_muted"]
    border    = COLORS["border"]
    accent    = COLORS["accent"]

    # Serializar para JS
    js_nodes = {}
    for nid, nd in NODES.items():
        js_nodes[nid] = {
            "id": nid,
            "label": nd["label"].replace("\n", " "),
            "type": nd["type"],
            "color": TYPE_COLOR[nd["type"]],
            "typeLabel": TYPE_LABEL[nd["type"]],
            "desc": nd["desc"],
            "metric": nd.get("metric", "—"),
            "subsectors": nd["subsectors"],
        }

    js_edges = [{"from": u, "to": v} for u, v in EDGES]
    js_subsector = subsector_id or ""

    graph_json = json.dumps({
        "nodes": js_nodes,
        "edges": js_edges,
        "subsectorId": js_subsector,
        "typeColors": TYPE_COLOR,
        "typeLabels": TYPE_LABEL,
    }, ensure_ascii=False)

    # vis.js minificado (v9.1.2) — self-contained, baixado do CDN e embutido via pyvis
    try:
        from pyvis.network import Network as _Net
        import tempfile, os
        _n = _Net(cdn_resources="in_line")  # parâmetro correto do pyvis
        _n.add_node(1)
        _n.add_edge(1, 1)
        _tmpf = tempfile.mktemp(suffix=".html")
        _n.save_graph(_tmpf)
        with open(_tmpf) as f:
            _raw = f.read()
        os.unlink(_tmpf)
        # Pegar o maior bloco <script> — é o vis.js (~467KB)
        _scripts = re.findall(r'<script[^>]*>(.*?)</script>', _raw, re.DOTALL)
        _vis_js_block = max(_scripts, key=len)
        VIS_SCRIPT = f'<script type="text/javascript">{_vis_js_block}</script>'
    except Exception as _e:
        # Fallback CDN (requer internet)
        VIS_SCRIPT = '<script src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>'

    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
{VIS_SCRIPT}
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{
  background:{bg}; color:{txt_pri};
  font-family:"Segoe UI",Arial,sans-serif;
  overflow:hidden; height:100vh; width:100vw;
}}
#network {{ width:100%; height:100vh; }}

/* Tooltip */
#tooltip {{
  display:none; position:fixed; z-index:9999;
  background:{bg_pri}; border:1.5px solid #3a3d45;
  border-radius:10px; padding:13px 15px;
  max-width:290px; pointer-events:none;
  box-shadow:0 6px 24px rgba(0,0,0,0.6);
  transition: opacity 0.12s;
}}
#tt-type  {{ font-size:11px; font-weight:bold; margin-bottom:3px; }}
#tt-title {{ font-size:14px; font-weight:bold; color:{txt_pri}; margin-bottom:7px; line-height:1.3; }}
#tt-desc  {{ font-size:12px; color:{txt_muted}; line-height:1.45; margin-bottom:7px; }}
#tt-metric-label {{ font-size:11px; color:#5a5e6a; display:inline; }}
#tt-metric-val   {{ font-size:11px; color:{txt_muted}; display:inline; }}

/* Legenda camadas */
#layer-bar {{
  position:fixed; bottom:0; left:0; right:0;
  background:rgba(14,17,23,0.82);
  display:flex; align-items:center; gap:18px;
  padding:7px 20px; border-top:1px solid {border};
  font-size:11px; color:{txt_muted};
  pointer-events:none;
}}
.layer-item {{ display:flex; align-items:center; gap:6px; }}
.layer-dot  {{ width:10px; height:10px; border-radius:50%; flex-shrink:0; }}

/* Hint */
#hint {{
  position:fixed; top:12px; right:16px;
  background:rgba(14,17,23,0.75);
  color:{txt_muted}; font-size:11px;
  padding:5px 12px; border-radius:10px;
  pointer-events:none; border:1px solid {border};
}}
</style>
</head>
<body>
<div id="network"></div>

<div id="tooltip">
  <div id="tt-type"></div>
  <div id="tt-title"></div>
  <div id="tt-desc"></div>
  <span id="tt-metric-label">Métrica: </span>
  <span id="tt-metric-val"></span>
</div>

<div id="layer-bar">
  <span>Camadas:</span>
  <div class="layer-item"><div class="layer-dot" style="background:#4FC3F7"></div>Macro Climático</div>
  <div class="layer-item"><div class="layer-dot" style="background:#FF7043"></div>Risco Físico</div>
  <div class="layer-item"><div class="layer-dot" style="background:#66BB6A"></div>Operacional</div>
  <div class="layer-item"><div class="layer-dot" style="background:#FFCA28"></div>Mercado / Comercial</div>
  <div class="layer-item"><div class="layer-dot" style="background:#AB47BC"></div>Financeiro / Crédito</div>
  <div class="layer-item"><div class="layer-dot" style="background:#26C6DA"></div>Risco de Transição</div>
  <span style="margin-left:auto; opacity:0.6">Clique num nó para ver conexões • Duplo-clique para resetar • Scroll para zoom</span>
</div>

<div id="hint">Carregando rede...</div>

<script type="text/javascript">
const GRAPH = {graph_json};

// ── Construir datasets vis.js ─────────────────────────────────────────────
function isSubRelevant(nodeId) {{
  if (!GRAPH.subsectorId) return true;
  const s = GRAPH.nodes[nodeId].subsectors;
  return s.includes('all') || s.includes(GRAPH.subsectorId);
}}

const nodesArr = Object.values(GRAPH.nodes).map(nd => {{
  const c = nd.color;
  const rel = isSubRelevant(nd.id);
  return {{
    id: nd.id,
    label: nd.label,
    shape: "dot",
    size: rel ? 18 : 12,
    color: {{
      background: c + (rel ? "55" : "18"),
      border:     c + (rel ? "ff" : "44"),
      highlight: {{ background: c + "cc", border: c }},
      hover:     {{ background: c + "88", border: c }},
    }},
    font: {{
      color: rel ? "#FAFAFA" : "rgba(250,250,250,0.2)",
      size: 12,
      face: "Segoe UI, Arial, sans-serif",
      strokeWidth: 2,
      strokeColor: "#0E1117",
    }},
    borderWidth: rel ? 2 : 1,
    opacity: rel ? 1 : 0.25,
    _type: nd.type,
    _subsectors: nd.subsectors,
    _desc: nd.desc,
    _metric: nd.metric,
    _typeLabel: nd.typeLabel,
    _color: c,
  }};
}});

const edgesArr = GRAPH.edges.map((e, i) => ({{
  id: i,
  from: e.from,
  to: e.to,
  arrows: {{ to: {{ enabled: true, scaleFactor: 0.5 }} }},
  color: {{ color: "rgba(90,95,110,0.30)", highlight: "#4FC3F7", hover: "#4FC3F7" }},
  width: 1,
  selectionWidth: 3,
  smooth: {{ type: "curvedCW", roundness: 0.1 }},
}}));

const visNodes = new vis.DataSet(nodesArr);
const visEdges = new vis.DataSet(edgesArr);

const container = document.getElementById("network");
const options = {{
  physics: {{
    enabled: true,
    solver: "forceAtlas2Based",
    forceAtlas2Based: {{
      gravitationalConstant: -60,
      centralGravity: 0.01,
      springLength: 160,
      springConstant: 0.08,
      damping: 0.4,
      avoidOverlap: 0.5,
    }},
    stabilization: {{ iterations: 200, updateInterval: 25 }},
    minVelocity: 0.75,
  }},
  interaction: {{
    hover: true,
    tooltipDelay: 80,
    hideEdgesOnDrag: true,
    multiselect: false,
    navigationButtons: false,
    keyboard: false,
  }},
  nodes: {{
    borderWidthSelected: 3,
  }},
  edges: {{
    hoverWidth: 2.5,
  }},
  layout: {{
    improvedLayout: true,
    randomSeed: 42,
  }},
}};

const network = new vis.Network(container, {{ nodes: visNodes, edges: visEdges }}, options);

// ── Hint ─────────────────────────────────────────────────────────────────
const hint = document.getElementById("hint");
network.once("stabilizationIterationsDone", () => {{
  network.fit({{ animation: {{ duration: 600, easingFunction: "easeInOutQuad" }} }});
  hint.textContent = "Clique num nó para ver conexões";
  setTimeout(() => {{ hint.style.opacity = "0"; hint.style.transition = "opacity 1s"; }}, 3000);
}});
network.on("stabilizationProgress", p => {{
  hint.textContent = "Organizando rede… " + Math.round(p.iterations/p.total*100) + "%";
}});

// ── Tooltip ──────────────────────────────────────────────────────────────
const tooltip = document.getElementById("tooltip");
let tooltipTimeout = null;

network.on("hoverNode", params => {{
  clearTimeout(tooltipTimeout);
  const nd = visNodes.get(params.node);
  if (!nd) return;
  document.getElementById("tt-type").textContent  = nd._typeLabel;
  document.getElementById("tt-type").style.color  = nd._color;
  document.getElementById("tt-title").textContent = nd.label;
  document.getElementById("tt-desc").textContent  = nd._desc;
  document.getElementById("tt-metric-val").textContent = nd._metric;
  tooltip.style.borderColor = nd._color + "88";

  const x = params.event.center.x, y = params.event.center.y;
  const tw = 290;
  tooltip.style.left = (x + tw + 20 > window.innerWidth ? x - tw - 14 : x + 18) + "px";
  tooltip.style.top  = Math.min(y + 10, window.innerHeight - 160) + "px";
  tooltip.style.display = "block";
  tooltip.style.opacity = "1";
}});

network.on("blurNode", () => {{
  tooltipTimeout = setTimeout(() => {{
    tooltip.style.display = "none";
  }}, 120);
}});

network.on("dragStart", () => {{ tooltip.style.display = "none"; }});
network.on("zoom",      () => {{ tooltip.style.display = "none"; }});

// ── Comportamento Obsidian ────────────────────────────────────────────────
let selectedNodeId = null;
const DEFAULT_EDGE_COLOR = "rgba(90,95,110,0.30)";
const HL_EDGE_COLOR      = "#4FC3F7";
const DIM_EDGE_COLOR     = "rgba(90,95,110,0.06)";

function resetAll() {{
  selectedNodeId = null;
  const updates = visNodes.get().map(nd => {{
    const rel = isSubRelevant(nd.id);
    const c   = nd._color;
    return {{
      id: nd.id,
      size: rel ? 18 : 12,
      color: {{
        background: c + (rel ? "55" : "18"),
        border:     c + (rel ? "ff" : "44"),
        highlight: {{ background: c + "cc", border: c }},
        hover:     {{ background: c + "88", border: c }},
      }},
      font: {{ color: rel ? "#FAFAFA" : "rgba(250,250,250,0.2)" }},
      borderWidth: rel ? 2 : 1,
    }};
  }});
  visNodes.update(updates);

  const edgeUp = visEdges.get().map(e => ({{
    id: e.id,
    color: {{ color: DEFAULT_EDGE_COLOR, highlight: HL_EDGE_COLOR, hover: HL_EDGE_COLOR }},
    width: 1,
  }}));
  visEdges.update(edgeUp);
}}

function highlightNode(nodeId) {{
  // Vizinhos diretos (bidirecional)
  const connected = new Set([nodeId]);
  visEdges.get().forEach(e => {{
    if (e.from === nodeId) connected.add(e.to);
    if (e.to   === nodeId) connected.add(e.from);
  }});

  // Nós
  const nodeUpdates = visNodes.get().map(nd => {{
    const isSelected  = nd.id === nodeId;
    const isNeighbor  = !isSelected && connected.has(nd.id);
    const isDimmed    = !connected.has(nd.id);
    const c = nd._color;
    return {{
      id: nd.id,
      size: isSelected ? 28 : isNeighbor ? 20 : 10,
      color: {{
        background: isSelected  ? c + "ee"
                  : isNeighbor  ? c + "88"
                  : c + "12",
        border:     isSelected  ? "#FFFFFF"
                  : isNeighbor  ? c + "cc"
                  : c + "25",
        highlight:  {{ background: c + "cc", border: c }},
        hover:      {{ background: c + "88", border: c }},
      }},
      font: {{
        color: isSelected ? "#FFFFFF"
             : isNeighbor ? "#FAFAFA"
             : "rgba(255,255,255,0.08)",
      }},
      borderWidth: isSelected ? 3 : isNeighbor ? 2 : 1,
    }};
  }});
  visNodes.update(nodeUpdates);

  // Arestas
  const edgeUpdates = visEdges.get().map(e => {{
    const linked = e.from === nodeId || e.to === nodeId;
    return {{
      id: e.id,
      color: {{ color: linked ? HL_EDGE_COLOR : DIM_EDGE_COLOR }},
      width: linked ? 2.5 : 0.5,
    }};
  }});
  visEdges.update(edgeUpdates);
}}

network.on("selectNode", params => {{
  const nodeId = params.nodes[0];
  if (selectedNodeId === nodeId) {{
    resetAll();
    return;
  }}
  selectedNodeId = nodeId;
  highlightNode(nodeId);
}});

network.on("deselectNode", () => {{
  if (selectedNodeId) resetAll();
}});

network.on("doubleClick", () => {{ resetAll(); }});
</script>
</body>
</html>"""
    return html
