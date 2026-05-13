# Climate Risk Tracker

> Sistema de monitoramento de risco climático para análise de crédito no setor de energia elétrica.  
> Desenvolvido para o **GAS Challenge 2026.1 — Insper × XP Inc.**

---

## Sobre o Projeto

O **Climate Risk Tracker** é um aplicativo desktop que mapeia como eventos climáticos se propagam em cascata até o risco de crédito de empresas do setor elétrico. A ferramenta conecta dados de clima, hidrologia e operação à exposição financeira de carteiras de investimento.

**Fluxo causal modelado:**
```
Clima → Recurso Hídrico → Operação → Comercial → Financeiro → Risco de Crédito
```

### Subsetores cobertos
| Subsetor | Variável-chave | Indicador de risco |
|----------|----------------|--------------------|
| Hidrelétrica | ENA / EAR | Exposição spot |
| Eólica | Fator de capacidade | Geração abaixo do P50 |
| Solar | Irradiação / PR | Degradação de receita |
| Termoelétrica | CVU / Despacho | Custo marginal |
| Biomassa | Disponibilidade de safra | Risco operacional |
| Nuclear | Disponibilidade | Receita garantida |

---

## Como Rodar

```bash
# 1. Clonar o repositório
git clone https://github.com/Pedro-Linhares/climate-risk-tracker.git
cd climate-risk-tracker

# 2. Instalar dependências
pip install -r requirements.txt

# 3. Rodar o app
python3 app.py
```

O app abre em tela cheia. Navegação: **Landing Page** → clica em "Energia Elétrica" → **Página do Setor** → clica num subsetor → **Análise do Subsetor**

---

## Estrutura do Projeto

```
credit_risk_app/
│
├── app.py                      # Ponto de entrada
├── requirements.txt
│
├── config/
│   ├── theme.py                # Cores, fontes e stylesheet (QSS)
│   ├── sectors.py              # Hierarquia setor → segmento → subsetor
│   ├── variables_catalog.py    # Parser do catálogo Excel de variáveis
│   └── api_sources.py          # URLs das APIs de dados (ONS, CCEE, INMET)
│
├── data/
│   ├── variaveis_energia.xlsx  # Catálogo de variáveis por subsetor
│   └── cache/                  # Cache local de dados baixados
│
└── src/
    ├── ui/                     # Telas e componentes visuais (PySide6)
    │   ├── main_window.py      # Janela principal + navegação por stack
    │   ├── landing_page.py     # Tela 1: seleção de setores
    │   ├── energy_page.py      # Tela 2: subsetores de energia
    │   ├── subsector_page.py   # Tela 3: análise detalhada do subsetor
    │   └── components/         # Widgets reutilizáveis (cards, charts, alerts)
    │
    ├── models/
    │   └── causal_chain.py     # Cadeias causais + simulação de choque
    │
    ├── data/                   # Clientes de API e cache
    │
    └── visuals/                # Gráficos Plotly (Sankey, gauge, waterfall)
```

---

## Arquitetura de Risco

O núcleo do sistema é o modelo de **propagação de choque** em `src/models/causal_chain.py`. Cada subsetor tem elasticidades calibradas entre estágios:

```python
propagate_shock("hidreletrica", shock=-30.0)
# → Clima:    -30.0%
# → Recurso:  -24.0%  (×0.80)
# → Operação: -18.0%  (×0.75)
# → Comercial: -10.8% (×0.60)
# → Financeiro: -7.6% (×0.70)
# → Crédito:   -6.4%  (×0.85)
```

O diagrama **Sankey** interativo visualiza essas dependências em tempo real.

---

## Tecnologias

| Biblioteca | Versão mín. | Uso |
|------------|------------|-----|
| PySide6 | 6.6+ | Interface desktop |
| PySide6-WebEngine | — | Renderização de gráficos Plotly |
| plotly | 5.0+ | Sankey, gauge, waterfall, séries temporais |
| pandas | 2.0+ | Leitura do Excel e manipulação de dados |
| openpyxl | 3.1+ | Engine .xlsx para pandas |
| requests | 2.28+ | Chamadas HTTP para APIs (ONS, CCEE) |
| feedparser | 6.0+ | Feeds RSS de notícias do setor |
| numpy | 1.24+ | Séries temporais de exemplo |

---

## Contexto do Challenge

Este projeto foi desenvolvido como resposta ao **GAS Challenge 2026.1**, uma competição universitária da Empresa Júnior de Ação Social do Insper em parceria com a **XP Inc.** O desafio propõe a criação de um sistema de monitoramento de risco climático para proteção de carteiras de investimento, avaliado nos critérios:

- Conteúdo técnico (metodologia de mensuração de risco)
- Criatividade e inovação
- Viabilidade e relevância para a companhia
- Estrutura e clareza da proposta

**Entrega final:** 14/05/2026 | **Pitch:** 22/05/2026 — SP Corporate Towers, XP Inc.
