# Climate Risk Tracker

Aplicativo desktop de monitoramento de risco climatico para analise de credito no setor de energia eletrica.  
Projeto desenvolvido para o **GAS Challenge 2026.1 (Insper + XP Inc.)**.

---

## Como rodar

```bash
# 1. Instalar dependencias (uma vez so)
pip install -r requirements.txt

# 2. Rodar o app
python3 app.py
```

O app abre em tela cheia. Navegacao:  
**Landing Page** → clica em "Energia Eletrica" → **Pagina do Setor** → clica num subsetor → **Pagina do Subsetor**

---

## Estrutura do projeto

```
credit_risk_app/
│
├── app.py                  # Ponto de entrada - roda o aplicativo
├── requirements.txt        # Bibliotecas necessarias
├── README.md               # Este arquivo
│
├── config/                 # Configuracoes fixas do app
│   ├── theme.py            # Cores, fontes e stylesheet visual (QSS)
│   ├── sectors.py          # Definicao de setores e subsetores
│   ├── variables_catalog.py # Parser do Excel de variaveis
│   └── api_sources.py      # URLs das APIs de dados
│
├── data/                   # Dados do app
│   ├── variaveis_energia.xlsx  # Catalogo de variaveis (Excel)
│   └── cache/              # Cache local de dados baixados
│
└── src/                    # Codigo-fonte principal
    ├── ui/                 # Interface visual (telas)
    │   ├── main_window.py      # Janela principal + navegacao
    │   ├── landing_page.py     # Tela 1: selecao de setores
    │   ├── energy_page.py      # Tela 2: subsetores de energia
    │   ├── subsector_page.py   # Tela 3: analise do subsetor
    │   └── components/         # Widgets reutilizaveis
    │       ├── card_widget.py      # Cards clicaveis
    │       ├── chart_widget.py     # Wrapper para graficos Plotly
    │       └── alert_widget.py     # Caixas de alerta
    │
    ├── models/             # Logica e regras de negocio
    │   └── causal_chain.py     # Cadeias causais + simulacao de choque
    │
    ├── data/               # Coleta e tratamento de dados
    │   └── (futuro: api_client.py, data_loader.py, cache.py)
    │
    └── visuals/            # Graficos e visualizacoes
        ├── sankey.py           # Diagrama Sankey da cadeia causal
        ├── charts.py           # Graficos reutilizaveis (barras, gauge)
        └── themes.py           # Paleta de cores para graficos
```

---

## Explicacao detalhada de cada arquivo

### `app.py` — Ponto de entrada

Este e o arquivo que voce roda para abrir o app. Ele faz 4 coisas:

1. Cria a aplicacao Qt (`QApplication`)
2. Define a fonte global do app
3. Aplica o tema escuro (chamando `get_global_stylesheet()` do `theme.py`)
4. Cria a `MainWindow` e exibe em tela cheia

**Quando modificar:** se quiser mudar o nome do app, o tamanho da janela, ou trocar entre `showMaximized()` e `show()` (janela menor).

```python
# Para abrir em tamanho fixo em vez de tela cheia:
window.setGeometry(100, 100, 1400, 800)
window.show()  # em vez de window.showMaximized()
```

---

### `config/theme.py` — Tema visual completo

Este arquivo controla **toda** a aparencia do app. Tem duas partes:

**1. Dicionario `COLORS`** — todas as cores usadas no app:
```python
COLORS = {
    "bg_primary": "#0E1117",      # Fundo principal (mais escuro)
    "bg_secondary": "#1A1D23",    # Fundo de cards e paineis
    "accent": "#F5A623",          # Dourado XP - cor de destaque
    "text_primary": "#FAFAFA",    # Texto branco
    "text_secondary": "#8B8D93",  # Texto cinza
    "success": "#00C853",         # Verde (risco baixo)
    "warning": "#FFB300",         # Amarelo (risco medio)
    "danger": "#FF3D00",          # Vermelho (risco alto)
    "border": "#2D2F36",          # Bordas
    # ... etc
}
```

**Para mudar uma cor:** basta alterar o valor hex. Por exemplo, para trocar o dourado por azul XP:
```python
"accent": "#1E88E5",  # azul em vez de dourado
```

**2. Funcao `get_global_stylesheet()`** — retorna uma string QSS gigante (QSS e o "CSS do Qt"). Essa string define o estilo de cada tipo de widget: botoes, labels, tabelas, sliders, scrollbars, etc.

**Para modificar o estilo de um widget:** procure o nome do widget dentro da funcao. Exemplos:
- `QPushButton` — todos os botoes
- `QPushButton[class="primary"]` — botoes primarios (dourado)
- `QTableWidget` — tabelas
- `QSlider` — sliders
- `QFrame[class="card"]` — cards

**Para adicionar um novo estilo:** adicione um bloco no final da string QSS:
```python
QLabel[class="meu_estilo"] {{
    color: {c['accent']};
    font-size: 20px;
}}
```
E no codigo do widget, use:
```python
label.setProperty("class", "meu_estilo")
```

---

### `config/sectors.py` — Setores e subsetores

Define a hierarquia do app: **Setor → Segmento → Subsetor**.

```python
SECTORS = [
    {
        "id": "energia",          # ID interno (usado no codigo)
        "name": "Energia Eletrica", # Nome exibido na tela
        "icon": "⚡",             # Emoji exibido no card
        "active": True,           # Se o setor esta funcional
        "segments": [
            {
                "id": "geracao",
                "name": "Geracao",
                "active": True,
                "subsectors": [
                    {"id": "hidreletrica", "name": "Hidreletrica", "icon": "💧", "sheet": "Energia Hidrelétrica"},
                    # ... mais subsetores
                ],
            },
            # Transmissao e Distribuicao (active: False = "em desenvolvimento")
        ],
    },
    # Agronegocio, Industria, Transportes (active: False)
]
```

**Para adicionar um novo subsetor de geracao:**
```python
{"id": "pchs", "name": "PCHs", "icon": "🏞️", "sheet": "Nome_da_Aba_no_Excel"},
```
Adicione dentro da lista `subsectors` do segmento `geracao`.

**Para ativar um novo setor:** mude `"active": False` para `True` e preencha os `segments`.

**Funcoes uteis:**
- `get_sector("energia")` — retorna o dict do setor
- `get_subsectors()` — retorna lista de subsetores de geracao
- `get_subsector("hidreletrica")` — retorna dict de um subsetor especifico

---

### `config/variables_catalog.py` — Parser do Excel

Este arquivo le o `data/variaveis_energia.xlsx` e transforma em dicts Python.

O Excel tem 7 abas:
- **Indicadores Gerais** — 6 blocos lado a lado (Operacional, Comercial, Regulatorio, Financeiro, Climatico, Financeiro Detalhado)
- **Energia Hidrelétrica, Eólica, Solar, etc.** — variaveis organizadas por categoria (Geografia, Operacional, Comercial, Ambiental, etc.)

**Funcoes que voce vai usar:**

```python
from config.variables_catalog import get_catalog, get_subsector_variables

# Todas as variaveis do app
catalog = get_catalog()

# Variaveis de um subsetor especifico
vars_hidro = get_subsector_variables("hidreletrica")
# Retorna lista de dicts:
# [{"variable": "Afluência", "metric": "ENA", "unit": "MWmed", "importance": "...", "sources": "ONS...", "category": "Geografia (Hidrologia)"}, ...]
```

**Para adicionar novas variaveis:** edite o Excel (`data/variaveis_energia.xlsx`). O parser le automaticamente. So garanta que a estrutura de cada aba siga o padrao:
```
Nome da Categoria (em negrito, sozinho na linha)
Variável / driver | Métrica / indicador | Unidade | Por que importa | Fontes
Valor 1           | Valor 2             | Valor 3 | Valor 4         | Valor 5
```

**Cache:** o catalogo e carregado uma vez e cacheado em memoria (`_CATALOG_CACHE`). Se editar o Excel, reinicie o app.

---

### `config/api_sources.py` — Fontes de dados

Lista as APIs e feeds RSS que o app pode usar para puxar dados.

```python
API_SOURCES = {
    "ons": {
        "base_url": "https://dados.ons.org.br/dataset",
        "endpoints": {"ena": "/ena-diaria-por-subsistema", ...},
    },
    # CCEE, INMET, etc.
}

RSS_FEEDS = [
    {"name": "Canal Energia", "url": "https://www.canalenergia.com.br/rss", "category": "energia"},
    # ...
]
```

**Para adicionar uma nova fonte de dados:** adicione um novo dict em `API_SOURCES` ou `RSS_FEEDS`.

---

### `src/ui/main_window.py` — Janela principal e navegacao

A janela usa `QStackedWidget` — imagine uma pilha de telas, onde so uma e visivel de cada vez.

```
stack index 0 → LandingPage    (Tela 1)
stack index 1 → EnergyPage     (Tela 2)
stack index 2 → SubsectorPage  (Tela 3)
```

A navegacao funciona por **sinais (signals)**. Quando o usuario clica em algo, a tela emite um sinal, e a `MainWindow` escuta e muda a tela:

```
LandingPage.sector_selected("energia") → MainWindow._on_sector_selected → stack.setCurrentIndex(1)
EnergyPage.subsector_selected("hidreletrica") → MainWindow._on_subsector_selected → stack.setCurrentIndex(2)
EnergyPage.back_requested → MainWindow._go_to_landing → stack.setCurrentIndex(0)
SubsectorPage.back_requested → MainWindow._go_to_energy → stack.setCurrentIndex(1)
```

**Para adicionar uma nova tela (ex: Tela 4 - Stress Simulator):**
1. Crie o arquivo `src/ui/stress_simulator.py` com uma classe que herda `QWidget`
2. No `main_window.py`, importe e adicione ao stack:
```python
from src.ui.stress_simulator import StressSimulator
self.stress_simulator = StressSimulator()
self.stack.addWidget(self.stress_simulator)  # index 3
```
3. Conecte um sinal para navegar ate ela:
```python
self.subsector_page.stress_requested.connect(lambda: self.stack.setCurrentIndex(3))
```

---

### `src/ui/landing_page.py` — Tela 1: Landing Page

Tela inicial com o titulo "Climate Risk Tracker" e cards dos setores.

**Estrutura visual:**
```
[       Climate Risk Tracker        ]  ← hero title
[Monitoramento de risco climatico...]  ← subtitle
[          _____ (linha dourada)    ]

[Energia Eletrica] [Agronegocio*] [Industria*] [Transportes*]
                                   (* = desabilitado)

[      GAS Challenge 2026.1 | XP Inc. + Insper      ]  ← footer
```

**Sinal emitido:** `sector_selected(str)` — emite o `id` do setor clicado (ex: `"energia"`).

**Para mudar o titulo/subtitulo:** edite as strings nos `QLabel` dentro de `_setup_ui()`.

**Para mudar a aparencia dos cards:** edite a classe `CardWidget` em `components/card_widget.py`.

---

### `src/ui/energy_page.py` — Tela 2: Energia Eletrica

Mostra os 6 subsetores de geracao como cards clicaveis.

**Estrutura visual:**
```
[← Voltar]     ⚡ Energia Eletrica

        Geracao | Transmissao | Distribuicao    ← abas (so Geracao ativa)
        ────────────────────────────────────

Subsetores de Geracao

[💧 Hidreletrica] [🌬️ Eolica    ] [☀️ Solar        ]
[   EAR: 52%    ] [   FC: 38%   ] [   PR: 81%      ]

[🔥 Termoeletrica] [🌿 Biomassa ] [☢️ Nuclear      ]
[   CVU: R$280   ] [   Safra: OK] [   Disp: 92%    ]
```

**Dados mockados:** os valores nos cards (EAR: 52%, FC: 38%, etc.) estao hardcoded no dict `mock_data` dentro de `_setup_ui()`. Quando voce conectar APIs reais, substitua esses valores.

```python
# Dentro de _setup_ui():
mock_data = {
    "hidreletrica": {"value": "EAR: 52%", "risk": COLORS["warning"]},
    # Para usar dados reais, troque por:
    # "hidreletrica": {"value": f"EAR: {ear_value}%", "risk": calcular_cor_risco(ear_value)},
}
```

**Sinal emitido:** `subsector_selected(str)` — emite o `id` do subsetor (ex: `"hidreletrica"`).

---

### `src/ui/subsector_page.py` — Tela 3: Analise do Subsetor

A tela mais complexa. Mostra a analise detalhada de um subsetor com:

**Estrutura visual:**
```
[← Voltar para Energia]     💧 Hidreletrica

[Clima      ] [Recurso Hidrico] [Operacao     ] [Comercial  ] [Financeiro] [Credito    ]
 • Precipit.   • ENA             • Geracao       • PLD         • Receita    • Div/EBITDA
 • Sazonal.    • EAR             • FC             • Expos.spot  • Margem     • DSCR
               • Vazao           • Vertimento     • MRE         • Opex/MWh

[Serie Temporal (Plotly)        ] [Diagrama Sankey (Plotly)      ]
[ENA historico com media        ] [Clima→Oper→Fin→Credito       ]

Alertas
⚠️ ENA abaixo da media historica — ENA caiu 18%...
⚠️ Reservatorios em nivel de atencao — EAR 52%...

[Ver todas variaveis] [Impacto financeiro] [Simulador de stress]
```

**Funcao principal: `load_subsector(subsector_id)`**

Chamada pela `MainWindow` quando o usuario seleciona um subsetor. Ela:
1. Busca a cadeia causal do subsetor (`get_chain()`)
2. Cria os cards de estagio (clima, operacao, etc.)
3. Gera o diagrama Sankey
4. Gera o grafico de serie temporal (dados de exemplo por enquanto)
5. Mostra alertas de exemplo

**Dados de exemplo:** tanto as series temporais (`_build_sample_timeseries`) quanto os alertas (`_get_sample_alerts`) usam dados mockados. Para substituir por dados reais:

```python
# Em vez de gerar dados aleatorios:
def _build_real_timeseries(self, subsector_id):
    from src.data.api_client import fetch_ena_data  # quando existir
    df = fetch_ena_data()
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df["data"], y=df["valor"], ...))
    return fig
```

**Para conectar os botoes (Ver variaveis, Impacto, Stress):** os `QPushButton` ja existem mas ainda nao estao conectados. Conecte-os assim:
```python
btn_vars.clicked.connect(self._show_variables_modal)
btn_stress.clicked.connect(self.stress_requested.emit)
```

---

### `src/ui/components/card_widget.py` — Cards reutilizaveis

Dois tipos de card:

**1. `CardWidget`** — card grande clicavel (usado na landing e energy page)
```python
card = CardWidget(
    card_id="hidreletrica",      # ID emitido no sinal clicked
    title="Hidreletrica",        # Texto principal
    icon="💧",                   # Emoji grande
    value="EAR: 52%",           # Valor em destaque (dourado)
    subtitle="Clique para...",   # Texto pequeno cinza
    risk_color="#FFB300",        # Bolinha colorida (verde/amarelo/vermelho)
    clickable=True,              # Se emite sinal ao clicar
)
card.clicked.connect(minha_funcao)  # conectar ao sinal
```

**2. `InfoCardWidget`** — card menor para exibir metricas
```python
info = InfoCardWidget(
    name="ENA",                  # Nome da variavel
    value="45.230",              # Valor atual
    variation="↓ -18%",          # Variacao (cor automatica: verde se +, vermelho se -)
    unit="MWmed",                # Unidade
)
```

**Para mudar tamanho dos cards:** edite `setMinimumSize()` e `setMaximumHeight()` em `_setup_style()`.

**Para mudar o layout interno:** edite `_setup_ui()`. A ordem dos widgets no `QVBoxLayout` define a ordem visual de cima para baixo.

---

### `src/ui/components/chart_widget.py` — Wrapper para Plotly

Este widget permite exibir qualquer grafico Plotly dentro do PySide6. Ele usa `QWebEngineView` (um mini-navegador embutido) para renderizar o HTML do Plotly.

**Como usar:**
```python
from src.ui.components.chart_widget import ChartWidget
import plotly.graph_objects as go

# Criar o widget
chart = ChartWidget(min_height=300)

# Criar um grafico Plotly normalmente
fig = go.Figure()
fig.add_trace(go.Scatter(x=[1,2,3], y=[4,5,6]))

# Exibir no widget
chart.set_figure(fig)

# Ou limpar
chart.clear()
```

**Template de cores:** o `PLOTLY_TEMPLATE` dentro deste arquivo garante que todos os graficos Plotly usem o mesmo tema escuro do app (fundo escuro, texto claro, grid sutil). Voce nao precisa configurar cores em cada grafico — o template e aplicado automaticamente no `set_figure()`.

**Para mudar o tema dos graficos:** edite o `PLOTLY_TEMPLATE` no inicio do arquivo.

---

### `src/ui/components/alert_widget.py` — Alertas

Widget de alerta com 3 niveis de severidade:

```python
from src.ui.components.alert_widget import AlertWidget

# Alerta vermelho (alto risco)
alert = AlertWidget(
    title="ENA abaixo da media",
    description="ENA caiu 18% em relacao a media...",
    severity="high"      # "high" = vermelho, "medium" = amarelo, "low" = verde
)
```

**Para adicionar um novo nivel de severidade:** edite os dicts `SEVERITY_COLORS`, `SEVERITY_BG` e `SEVERITY_ICONS` no inicio da classe.

---

### `src/models/causal_chain.py` — Cadeias causais (CORE do app)

Este e o **cerebro conceitual** do app. Define como variaveis climaticas impactam o credito em cascata.

**Estrutura de cada cadeia:**
```python
CAUSAL_CHAINS = {
    "hidreletrica": {
        "name": "Hidreletrica",
        "stages": [
            {
                "id": "clima",
                "name": "Clima",
                "color": "#4FC3F7",       # Cor usada no Sankey e nos cards
                "variables": [
                    {"name": "Precipitacao", "unit": "mm", "key_metric": "Chuva acumulada"},
                    # ...
                ],
            },
            # ... mais estagios: recurso, operacao, comercial, financeiro, credito
        ],
        "elasticities": {
            ("clima", "recurso"): 0.80,    # Se clima varia 10%, recurso varia 8%
            ("recurso", "operacao"): 0.75,  # Se recurso varia 10%, operacao varia 7.5%
            # ...
        },
    },
    # eolica, solar, termoeletrica, biomassa, nuclear...
}
```

**Elasticidades:** sao coeficientes de sensibilidade entre estagios. Significam "se o estagio anterior varia X%, este estagio varia X% * elasticidade". Exemplo:
- Precipitacao cai 30%
- ENA cai 30% * 0.80 = 24%
- Geracao cai 24% * 0.75 = 18%
- E assim por diante

**Funcao `propagate_shock(subsector_id, initial_shock_pct)`:**
```python
from src.models.causal_chain import propagate_shock

# Simular queda de 30% nas variaveis climaticas da hidreletrica
resultado = propagate_shock("hidreletrica", -30.0)
# Retorna:
# [{"stage": "Clima", "impact_pct": -30.0, ...},
#  {"stage": "Recurso Hidrico", "impact_pct": -24.0, ...},
#  {"stage": "Operacao", "impact_pct": -18.0, ...},
#  {"stage": "Comercial", "impact_pct": -10.8, ...},
#  {"stage": "Financeiro", "impact_pct": -7.56, ...},
#  {"stage": "Risco de Credito", "impact_pct": -6.43, ...}]
```

**Para ajustar sensibilidades:** edite os valores em `elasticities`. Valores maiores (proximo de 1.0) = maior sensibilidade. Valores menores (proximo de 0) = mais isolado.

**Para adicionar uma variavel a um estagio:**
```python
# Dentro de stages → operacao → variables, adicione:
{"name": "Nova Variavel", "unit": "MWh", "key_metric": "Descricao curta"},
```

**Para adicionar um subsetor inteiro:** copie a estrutura de um existente, mude o `id` e ajuste `stages`, `variables` e `elasticities`.

---

### `src/visuals/sankey.py` — Diagrama Sankey

Gera o diagrama de fluxo causal usando Plotly `go.Sankey`. Cada variavel e um **no** e as conexoes entre estagios sao os **links**.

```python
from src.visuals.sankey import build_sankey_figure

fig = build_sankey_figure("hidreletrica")
# Retorna uma go.Figure pronta para usar com chart_widget.set_figure(fig)
```

**Como funciona internamente:**
1. Pega a cadeia do subsetor (`get_chain()`)
2. Cria um no para cada variavel, posicionado horizontalmente por estagio
3. Conecta todos os nos de um estagio com todos os nos do proximo
4. A espessura dos links e proporcional a elasticidade

**Para mudar as cores dos nos:** edite o campo `"color"` em cada estagio dentro de `causal_chain.py`.

**Para mudar a transparencia dos links:** edite o `0.3` em `f"rgba({_hex_to_rgb(color)}, 0.3)"`.

---

### `src/visuals/charts.py` — Graficos reutilizaveis

Funcoes prontas para gerar graficos comuns:

**1. Barras comparativas (antes/depois):**
```python
from src.visuals.charts import create_bar_comparison

fig = create_bar_comparison(
    categories=["Receita", "Custo", "EBITDA"],
    before_values=[100, 40, 60],
    after_values=[92, 46, 46],
    title="Impacto no Stress Test",
)
```

**2. Gauge de risco:**
```python
from src.visuals.charts import create_gauge

fig = create_gauge(value=65, title="Nivel de Risco", max_val=100)
# 0-33 = verde, 33-66 = amarelo, 66-100 = vermelho
```

**3. Waterfall de propagacao:**
```python
from src.visuals.charts import create_impact_waterfall

fig = create_impact_waterfall(
    stages=["Clima", "Recurso", "Operacao", "Financeiro", "Credito"],
    impacts=[-30, -24, -18, -7.5, -6.4],
)
```

---

### `src/visuals/themes.py` — Paleta de cores

Paleta de cores para graficos Plotly:

```python
PLOTLY_COLORS = [...]   # 8 cores para series de dados
RISK_COLORS = {...}     # low/medium/high
STAGE_COLORS = {...}    # cores por estagio da cadeia causal
```

**Usar em graficos:**
```python
from src.visuals.themes import PLOTLY_COLORS
fig.add_trace(go.Scatter(..., line=dict(color=PLOTLY_COLORS[0])))
```

---

### `data/variaveis_energia.xlsx` — Catalogo de variaveis

Planilha Excel com todas as variaveis monitoradas, organizadas por aba:

| Aba | Subsetor | Variaveis |
|-----|----------|-----------|
| Indicadores Gerais | Todos | ~50 variaveis em 6 blocos |
| Energia Hidrelétrica | Hidro | 12 variaveis |
| Energia Eólica | Eolica | 9 variaveis |
| Energia Solar | Solar | 11 variaveis |
| Termoelétrica | Termica | 11 variaveis |
| Biomassa | Biomassa | 12 variaveis |
| Nuclear | Nuclear | 7 variaveis |

Cada variavel tem: nome, metrica/indicador, unidade, "por que importa" e fontes.

**Para editar:** abra no Excel, edite, salve, e reinicie o app. O parser (`variables_catalog.py`) le automaticamente.

---

## Fluxo de navegacao (como o usuario usa)

```
app.py inicia
    ↓
MainWindow cria 3 telas no QStackedWidget
    ↓
Tela 1: LandingPage (index 0)
    │  Usuario clica "Energia Eletrica"
    │  → emite signal sector_selected("energia")
    │  → MainWindow muda para index 1
    ↓
Tela 2: EnergyPage (index 1)
    │  Usuario clica "Hidreletrica"
    │  → emite signal subsector_selected("hidreletrica")
    │  → MainWindow chama subsector_page.load_subsector("hidreletrica")
    │  → MainWindow muda para index 2
    ↓
Tela 3: SubsectorPage (index 2)
    │  Mostra cards, Sankey, graficos e alertas
    │  Usuario clica "← Voltar para Energia"
    │  → emite signal back_requested
    │  → MainWindow muda para index 1
    ↓
(volta para Tela 2)
```

---

## Fluxo de dados (de onde vem a informacao)

```
variaveis_energia.xlsx
    ↓ (parseado por variables_catalog.py)
    ↓
config/variables_catalog.py  →  get_subsector_variables("hidreletrica")
                                 retorna lista de dicts com todas as variaveis

src/models/causal_chain.py   →  get_chain("hidreletrica")
                                 retorna cadeia: Clima→Recurso→Operacao→Comercial→Financeiro→Credito
                              →  propagate_shock("hidreletrica", -30)
                                 retorna impacto cascata: -30% → -24% → -18% → ...

src/visuals/sankey.py        →  build_sankey_figure("hidreletrica")
                                 retorna grafico Plotly do diagrama Sankey

src/ui/subsector_page.py     →  combina tudo e exibe na tela
```

---

## Como fazer modificacoes comuns

### Mudar cores do app
Edite `config/theme.py` → dicionario `COLORS`.

### Mudar dados dos cards na pagina de energia
Edite `src/ui/energy_page.py` → dict `mock_data` dentro de `_setup_ui()`.

### Adicionar um novo subsetor
1. Adicione a aba no Excel (`data/variaveis_energia.xlsx`)
2. Adicione o subsetor em `config/sectors.py` → lista `subsectors`
3. Adicione a cadeia causal em `src/models/causal_chain.py` → dict `CAUSAL_CHAINS`
4. Adicione alertas de exemplo em `src/ui/subsector_page.py` → `_get_sample_alerts()`

### Adicionar uma nova tela
1. Crie `src/ui/minha_tela.py` com classe herdando `QWidget`
2. Importe e adicione ao stack em `src/ui/main_window.py`
3. Conecte sinais de navegacao

### Conectar uma API real
1. Crie `src/data/api_client.py` com funcoes de fetch
2. Chame essas funcoes no `subsector_page.py` em vez dos dados mockados
3. Implemente cache em `src/data/cache.py` para nao depender de internet

### Mudar as elasticidades do stress test
Edite `src/models/causal_chain.py` → dict `elasticities` de cada subsetor. Valor 1.0 = impacto total, 0.5 = metade do impacto.

---

## Tecnologias usadas

| Biblioteca | Versao minima | Para que serve |
|------------|--------------|----------------|
| PySide6 | 6.6+ | Interface desktop (janelas, botoes, layouts) |
| PySide6-WebEngine | (incluso) | Renderizar graficos Plotly dentro do app |
| plotly | 5.0+ | Graficos interativos (linhas, barras, Sankey, gauge) |
| pandas | 2.0+ | Ler Excel e manipular dados |
| openpyxl | 3.1+ | Engine para pandas ler .xlsx |
| requests | 2.28+ | Fazer chamadas HTTP para APIs |
| feedparser | 6.0+ | Parsear feeds RSS de noticias |
| numpy | 1.24+ | Gerar dados de exemplo (series temporais) |
