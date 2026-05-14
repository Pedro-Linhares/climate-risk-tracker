"""
Tela 3 - Dashboard de analise do subsetor.

Layout fixo, conteudo dinamico por subsetor:
  Header  ← Voltar  |  ⚡ Energia Eletrica
  Tabs    Geracao | Transmissao | Distribuicao
  ─────────────────────────────────────────────
  Subheader: icon + nome + badge + data
  ┌──────────────┬───────────────┬───────────────┐
  │ Variaveis    │  Grafico 1    │  Grafico 2    │  ← linha superior
  │ Operacionais │  (risco cli.) │  (risco cli.) │
  ├──────────────┼───────────────┼───────────────┤
  │ Resumo /     │  Cards 2x2    │  Noticias     │  ← linha inferior
  │ Sensibilidade│  secundarios  │               │
  └──────────────┴───────────────┴───────────────┘
  ─────────────────────────────────────────────
  [Alertas horizontais]   [Ver variaveis] [Impacto $]
"""

from datetime import date

import numpy as np
import plotly.graph_objects as go

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QCursor, QFont
from PySide6.QtWidgets import (
    QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QSizePolicy, QVBoxLayout, QWidget,
)

from config.sectors import get_subsector
from config.subsector_dashboard import get_dashboard_config
from config.theme import COLORS
from src.data import data_loader
from src.ui.components.chart_widget import ChartWidget, PLOTLY_TEMPLATE


def _rgba(hex_color: str, alpha: float) -> str:
    """Converte '#RRGGBB' em 'rgba(r,g,b,a)' (Plotly não aceita hex de 8 dígitos)."""
    h = hex_color.lstrip("#")
    if len(h) >= 6:
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        return f"rgba({r},{g},{b},{alpha})"
    return hex_color


# Mapeamento de data_source/chart_type → label de fonte para o footer dos gráficos
_SOURCE_LABELS: dict[str, str] = {
    "weather":     "Open-Meteo archive-api (dados meteorológicos históricos)",
    "ena":         "ONS Dados Abertos — Energia Natural Afluente (ENA)",
    "ear":         "ONS Dados Abertos — Energia Armazenada nos Reservatórios (EAR)",
    "ons":         "ONS Dados Abertos — Sistema Interligado Nacional",
    "inpe":        "INPE BDQueimadas — Focos de Queimada",
    "ana":         "ANA HidroWeb — Agência Nacional de Águas",
    "aneel":       "ANEEL — Agência Nacional de Energia Elétrica",
    "ibge":        "IBGE — Dados socioeconômicos",
    "mock":        "Dado estimado (integração com fonte real em breve)",
    "manual":      "Dado de referência (BEN/EPE 2024)",
}


def _chart_source_label(chart_cfg: dict) -> str:
    """Retorna label de fonte para o footer dado um chart_cfg."""
    # Prioridade: campo 'source' explícito → data_source mapeado → fallback
    if chart_cfg.get("source"):
        return chart_cfg["source"]
    ds = chart_cfg.get("data_source", "")
    return _SOURCE_LABELS.get(ds, "ONS / INMET / Open-Meteo")


# ══════════════════════════════════════════════════════════════════
#  DADOS ESTATICOS DE NOTICIAS POR SUBSETOR
# ══════════════════════════════════════════════════════════════════

_NEWS: dict[str, list[dict]] = {
    "hidreletrica": [
        {"icon": "\U0001F327", "title": "Chuvas abaixo da média no Sudeste",
         "desc": "Reservatórios seguem em trajetória de queda.", "date": "03/05", "time": "08:35"},
        {"icon": "\U0001F4CA", "title": "ONS revisa projeção de afluência",
         "desc": "Expectativa de volumes inferiores à média histórica.", "date": "03/05", "time": "07:12"},
        {"icon": "\U0001F4A7", "title": "EAR do SIN recua para 66%",
         "desc": "Queda de 5 p.p. em relação ao mês anterior.", "date": "02/05", "time": "18:47"},
        {"icon": "\U0001F321", "title": "Temperaturas elevadas aumentam evaporação",
         "desc": "Impacto direto na disponibilidade hídrica nos reservatórios.", "date": "02/05", "time": "15:20"},
        {"icon": "\U0001F30A", "title": "Expansão de PCHs avança na Região Sul",
         "desc": "Novos projetos somam 1,2 GW em implantação.", "date": "02/05", "time": "11:05"},
    ],
    "eolica": [
        {"icon": "\U0001F4A8", "title": "Vento acima da média no Nordeste",
         "desc": "Fator de capacidade eólico supera 45% na semana.", "date": "03/05", "time": "09:15"},
        {"icon": "\u26A1", "title": "Brasil ultrapassa 32 GW instalados",
         "desc": "Expansão eólica bate recorde no primeiro trimestre.", "date": "02/05", "time": "14:30"},
        {"icon": "\u26A0", "title": "Curtailment elevado no RN",
         "desc": "Restrições de rede limitam geração em 3,1%.", "date": "02/05", "time": "11:00"},
        {"icon": "\U0001F300", "title": "Evento climático pode elevar ventos",
         "desc": "Previsão de rajadas acima de 20 m/s na próxima semana.", "date": "01/05", "time": "16:45"},
        {"icon": "\U0001F4C8", "title": "Leilão eólico previsto para junho",
         "desc": "MME aguarda projetos com 5 GW de capacidade.", "date": "01/05", "time": "10:00"},
    ],
    "solar": [
        {"icon": "\u2600\uFE0F", "title": "Irradiação acima da média no Nordeste",
         "desc": "Fator de capacidade solar supera 25% na região.", "date": "03/05", "time": "10:00"},
        {"icon": "\U0001F4CA", "title": "GD solar cresce 40% em 2025",
         "desc": "Micro e minigeração batem recorde de instalações.", "date": "02/05", "time": "09:00"},
        {"icon": "\U0001F321", "title": "Onda de calor reduz performance ratio",
         "desc": "Temperaturas > 40°C afetam eficiência dos painéis.", "date": "02/05", "time": "14:20"},
        {"icon": "\u2601\uFE0F", "title": "Nebulosidade acima da média no CO",
         "desc": "Cobertura de nuvens 15% acima da sazonalidade esperada.", "date": "01/05", "time": "11:30"},
        {"icon": "\U0001F6E0", "title": "Novo leilão solar em julho",
         "desc": "ANEEL abre edital para 3 GW de geração centralizada.", "date": "01/05", "time": "08:00"},
    ],
    "termoeletrica": [
        {"icon": "\U0001F525", "title": "Despacho térmico sobe 18% em abril",
         "desc": "Baixa hidraulicidade eleva acionamento de térmicas.", "date": "03/05", "time": "08:00"},
        {"icon": "\U0001F4B0", "title": "PLD atinge R$ 320/MWh",
         "desc": "Alta no preço impacta custos de energia não contratada.", "date": "02/05", "time": "17:00"},
        {"icon": "\U0001F4A8", "title": "Gás natural sobe no mercado spot",
         "desc": "Cotação internacional impacta CVU das usinas a gás.", "date": "02/05", "time": "13:00"},
        {"icon": "\U0001F30D", "title": "Créditos de carbono sobem no BVRio",
         "desc": "Mercado voluntário pressiona custo total de emissões.", "date": "01/05", "time": "10:00"},
        {"icon": "\u26A0", "title": "MME avalia despacho de emergência",
         "desc": "Térmicas a óleo podem ser acionadas no período seco.", "date": "01/05", "time": "09:00"},
    ],
    "biomassa": [
        {"icon": "\U0001F33E", "title": "Safra de cana 2025/26 em andamento",
         "desc": "Produção dentro do esperado; cogeração estável.", "date": "03/05", "time": "09:00"},
        {"icon": "\U0001F525", "title": "Focos de queimada sobem 45% no CO",
         "desc": "Impacto logístico na colheita e transporte de bagaço.", "date": "02/05", "time": "15:00"},
        {"icon": "\U0001F327", "title": "Seca prolongada preocupa setor",
         "desc": "Irrigação pode reduzir produtividade da cana em 12%.", "date": "02/05", "time": "11:00"},
        {"icon": "\U0001F4CA", "title": "Cogeração exporta 3,2 TWh em abril",
         "desc": "Setor sucroenergético mantém expansão de geração.", "date": "01/05", "time": "14:00"},
        {"icon": "\U0001F527", "title": "ANEEL aprova novos projetos de biomassa",
         "desc": "700 MW de novos projetos de bagaço licenciados.", "date": "01/05", "time": "10:30"},
    ],
    "nuclear": [
        {"icon": "\u2622\uFE0F", "title": "Angra 2 opera com fator de capacidade 92%",
         "desc": "Próxima parada programada prevista para agosto.", "date": "03/05", "time": "08:00"},
        {"icon": "\U0001F30A", "title": "Nível do mar monitorado na costa de Angra",
         "desc": "Ressaca prevista para o fim de semana; acompanhamento ativo.", "date": "02/05", "time": "16:00"},
        {"icon": "\u26A0", "title": "CNEN realiza inspeção periódica",
         "desc": "Revisão de procedimentos de segurança sem irregularidades.", "date": "02/05", "time": "10:00"},
        {"icon": "\U0001F4B0", "title": "Urânio sobe 12% no mercado spot",
         "desc": "INB avalia recomposição de estoques para 2027.", "date": "01/05", "time": "14:00"},
        {"icon": "\U0001F321", "title": "Temperatura da água estável em Angra",
         "desc": "Sistema de resfriamento operando dentro dos limites.", "date": "01/05", "time": "09:00"},
    ],
    # ── Transmissão ──────────────────────────────────────────────
    "linhas_at": [
        {"icon": "\u26A1", "title": "Tempestade causa 12 desligamentos no SE",
         "desc": "ONS ativa plano de contingência; restauração em andamento.", "date": "03/05", "time": "07:30"},
        {"icon": "\U0001F4CA", "title": "Disponibilidade FT recua 0,4 p.p.",
         "desc": "Indisponibilidade forçada sobe com chuvas do período.", "date": "02/05", "time": "15:00"},
        {"icon": "\U0001F525", "title": "Focos de queimada ameaçam faixa de servidão",
         "desc": "ANEEL notifica concessionárias para inspeção preventiva.", "date": "02/05", "time": "11:00"},
        {"icon": "\u26A0", "title": "Rajadas de 28 m/s registradas no Nordeste",
         "desc": "Alerta do INMET para possível interrupção em linhas de 230 kV.", "date": "01/05", "time": "18:00"},
        {"icon": "\U0001F527", "title": "ANEEL abre consulta sobre novos critérios de disponibilidade",
         "desc": "Revisão da Parcela Variável pode impactar RAP das transmissoras.", "date": "01/05", "time": "09:00"},
    ],
    "subestacoes": [
        {"icon": "\U0001F30A", "title": "Alagamento atinge subestação no litoral de SP",
         "desc": "Dois transformadores desligados preventivamente; sem impacto ao SIN.", "date": "03/05", "time": "06:45"},
        {"icon": "\U0001F321", "title": "Onda de calor pressiona transformadores no CO",
         "desc": "ONS eleva alerta térmico para equipamentos de 500 kV.", "date": "02/05", "time": "14:20"},
        {"icon": "\u26A1", "title": "Descarga atmosférica danifica equipamento em SE de MG",
         "desc": "Sistema de proteção atuou; restauração em 4 horas.", "date": "02/05", "time": "09:00"},
        {"icon": "\U0001F527", "title": "Programa de modernização de subestações avança",
         "desc": "R$ 1,2 bi em automação de SEs aprovados pela ANEEL.", "date": "01/05", "time": "13:00"},
        {"icon": "\U0001F4CA", "title": "Disponibilidade de subestações atinge 99,1%",
         "desc": "Resultado acima da meta regulatória pelo 3º mês consecutivo.", "date": "01/05", "time": "08:00"},
    ],
    "interligacoes": [
        {"icon": "\U0001F517", "title": "Restrição no corredor Norte–Sudeste ampliada",
         "desc": "ONS reduz limite de intercâmbio em 800 MW por restrição de rede.", "date": "03/05", "time": "10:00"},
        {"icon": "\U0001F4C8", "title": "Fila de acesso ao sistema supera 400 GW",
         "desc": "Projetos renováveis aguardam capacidade de transmissão.", "date": "02/05", "time": "16:00"},
        {"icon": "\U0001F527", "title": "Leilão de transmissão T-10 previsto para agosto",
         "desc": "EPE publica edital com 8 lotes e R$ 3,4 bi em RAP máximo.", "date": "02/05", "time": "09:00"},
        {"icon": "\u26A0", "title": "Gargalos no Nordeste limitam exportação solar",
         "desc": "Curtailment de renováveis por falta de transmissão atinge recorde.", "date": "01/05", "time": "15:00"},
        {"icon": "\U0001F4B0", "title": "Revisão do TUST prevista para 2026",
         "desc": "ANEEL abre audiência pública sobre nova metodologia tarifária.", "date": "01/05", "time": "11:00"},
    ],
    "obras_rap": [
        {"icon": "\U0001F3D7", "title": "18,5% das obras de transmissão estão em atraso",
         "desc": "Licenciamento ambiental é o principal gargalo, aponta ABRATE.", "date": "03/05", "time": "08:00"},
        {"icon": "\U0001F4B0", "title": "Transmissoras recebem RAP de R$ 22,4 bi em 2025",
         "desc": "Ciclo de reajuste dentro do esperado; revisão em 2026.", "date": "02/05", "time": "13:00"},
        {"icon": "\U0001F4CB", "title": "Deságio médio de 31,7% no último leilão T-9",
         "desc": "Competição acirrada comprime margens das transmissoras.", "date": "02/05", "time": "10:00"},
        {"icon": "\u26A0", "title": "Chuvas atrasam obras em MG e GO",
         "desc": "Frente fria prolonga paralisação de 4 frentes de obra.", "date": "01/05", "time": "16:00"},
        {"icon": "\U0001F527", "title": "IBAMA acelera licenças para 12 lotes de transmissão",
         "desc": "Medida busca destravar R$ 8 bi em investimentos parados.", "date": "01/05", "time": "09:00"},
    ],
    # ── Distribuição ─────────────────────────────────────────────
    "qualidade_op": [
        {"icon": "\u26A1", "title": "DEC sobe após tempestade no litoral de SP",
         "desc": "Mais de 280 mil consumidores ficaram sem energia por 6h em média.", "date": "03/05", "time": "07:00"},
        {"icon": "\U0001F4CA", "title": "ANEEL publica ranking de qualidade — 1T25",
         "desc": "Distribuidoras do Norte têm pior DEC e FEC do país.", "date": "02/05", "time": "14:00"},
        {"icon": "\U0001F321", "title": "Onda de calor eleva FEC nas capitais",
         "desc": "Sobrecarga de transformadores causa 1.400 interrupções em 3 dias.", "date": "02/05", "time": "09:30"},
        {"icon": "\U0001F4B0", "title": "Compensações por continuidade somam R$ 48 mi",
         "desc": "Valor 22% acima do registrado no mesmo período de 2024.", "date": "01/05", "time": "15:00"},
        {"icon": "\U0001F527", "title": "ANEEL aprova planos de emergência climática",
         "desc": "Distribuidoras devem apresentar protocolos para eventos extremos.", "date": "01/05", "time": "10:00"},
    ],
    "perdas": [
        {"icon": "\U0001F4C9", "title": "Perdas totais chegam a 14,2% no 1T25",
         "desc": "Resultado 0,8 p.p. acima da meta regulatória da ANEEL.", "date": "03/05", "time": "09:00"},
        {"icon": "\U0001F321", "title": "Calor aumenta consumo e eleva perdas técnicas",
         "desc": "Temperatura média de 34°C no Sudeste pressiona rede de BT.", "date": "02/05", "time": "16:00"},
        {"icon": "\U0001F4B8", "title": "Inadimplência avança com crise no Norte/CO",
         "desc": "Distribuidoras pedem revisão do modelo de compensação social.", "date": "02/05", "time": "11:00"},
        {"icon": "\U0001F4F1", "title": "Smart meters reduzem perdas em projetos piloto",
         "desc": "CPFL registra queda de 2,1 p.p. em perdas comerciais após rollout.", "date": "01/05", "time": "14:00"},
        {"icon": "\U0001F527", "title": "ANEEL reforça combate ao furto de energia",
         "desc": "Operações em conjunto com polícia resultam em 840 flagrantes.", "date": "01/05", "time": "10:00"},
    ],
    "redes_geo": [
        {"icon": "\U0001F327", "title": "Alagamentos destroem 340 postes no RS",
         "desc": "Restauração da rede rural pode levar até 15 dias em áreas rurais.", "date": "03/05", "time": "06:30"},
        {"icon": "\U0001F525", "title": "Queimadas no CO ameaçam 21% da rede rural",
         "desc": "CEMADEN emite alerta crítico para 8 distribuidoras regionais.", "date": "02/05", "time": "14:00"},
        {"icon": "\u26A0", "title": "Deslizamentos em SC afetam alimentadores",
         "desc": "38 alertas CEMADEN ativos; equipes de campo mobilizadas.", "date": "02/05", "time": "10:00"},
        {"icon": "\U0001F333", "title": "Vegetação é causa de 28% das interrupcões rurais",
         "desc": "ANEEL exige plano de poda para distribuidoras com DEC acima da meta.", "date": "01/05", "time": "15:00"},
        {"icon": "\U0001F5FA", "title": "Mapeamento de ativos em áreas de risco avança",
         "desc": "ONS e ANEEL ampliam base geoespacial de risco climático.", "date": "01/05", "time": "09:00"},
    ],
    "mmgd": [
        {"icon": "\u2600\uFE0F", "title": "MMGD solar ultrapassa 38 GW instalados",
         "desc": "Crescimento de 42% em 12 meses; Nordeste lidera expansão.", "date": "03/05", "time": "08:00"},
        {"icon": "\U0001F697", "title": "VEs registram 78% de crescimento em 2025",
         "desc": "Concentração de carregamento noturno pressiona redes de distribuição.", "date": "02/05", "time": "15:00"},
        {"icon": "\U0001F4CA", "title": "ANEEL revisa regulação de MMGD para 2026",
         "desc": "Foco em inserção em redes de BT e gestão de sobretensão.", "date": "02/05", "time": "11:00"},
        {"icon": "\U0001F4F1", "title": "Smart meters MMGD chegam a 42,8% das UCs",
         "desc": "Medição bidirecional reduz perdas e facilita gestão da GD.", "date": "01/05", "time": "14:00"},
        {"icon": "\U0001F50B", "title": "Armazenamento distribuído cresce 120% no ano",
         "desc": "Baterias residenciais somam 1,24 GWh; reduzem pico de demanda.", "date": "01/05", "time": "09:00"},
    ],
    # ── Edificacoes ──────────────────────────────────────────────
    "residencial": [
        {"icon": "\U0001F3E0", "title": "Ondas de calor elevam demanda de resfriamento",
         "desc": "Consumo residencial de energia sobe 18% no verao.", "date": "03/05", "time": "09:00"},
        {"icon": "\U0001F327", "title": "Chuvas intensas causam alagamentos em SP",
         "desc": "400 imoveis afetados; seguradoras registram aumento de 32% nos acionamentos.", "date": "02/05", "time": "16:00"},
        {"icon": "\U0001F321", "title": "Temperatura media do pais sobe 1,8 °C",
         "desc": "INMET registra tendencia de alta que impacta conforto termico residencial.", "date": "02/05", "time": "11:00"},
        {"icon": "\U0001F4B0", "title": "Seguro residencial sobe 22% com eventos extremos",
         "desc": "Alagamentos e granizo elevam sinistros em regioes Sudeste e Sul.", "date": "01/05", "time": "14:00"},
        {"icon": "\U0001F6E1", "title": "Nova norma exige resistencia climatica em edificios",
         "desc": "ABNT publica revisao que obriga isolamento termico em novas construcoes.", "date": "01/05", "time": "10:00"},
    ],
    "comercial": [
        {"icon": "\U0001F4A1", "title": "Calor recorde eleva consumo de ar-condicionado",
         "desc": "Shopping centers registram aumento de 25% na conta de energia.", "date": "03/05", "time": "08:30"},
        {"icon": "\U0001F327", "title": "Enchentes afetam centros comerciais no RS",
         "desc": "12 shoppings fechados; prejuizo estimado em R$ 180 mi.", "date": "02/05", "time": "15:00"},
        {"icon": "\U0001F4CA", "title": "Eficiencia energetica vira diferencial competitivo",
         "desc": "Edificios com certificacao LEED registram 30% menos gasto com energia.", "date": "02/05", "time": "10:00"},
        {"icon": "⚠", "title": "CEMADEN emite alerta para granizo no Sul",
         "desc": "Coberturas e fachadas de vidro podem ser danificadas.", "date": "01/05", "time": "17:00"},
        {"icon": "\U0001F4B8", "title": "Seguradoras sobem franquias para imoveis em area de risco",
         "desc": "Revision de apolicies atinge 8% dos contratos comerciais no Brasil.", "date": "01/05", "time": "09:00"},
    ],
    "industrial": [
        {"icon": "\U0001F321", "title": "Calor afeta produtividade em fabricas sem climatizacao",
         "desc": "Pesquisa FIESP aponta queda de 11% na eficiencia operacional acima de 35 °C.", "date": "03/05", "time": "07:30"},
        {"icon": "\U0001F4A7", "title": "Escassez hidrica ameaca processos industriais intensivos",
         "desc": "Setores quimico e metalurgico ja enfrentam restricoes de captacao.", "date": "02/05", "time": "14:00"},
        {"icon": "⚡", "title": "Interrupcoes eletricas custam R$ 2,3 bi ao setor",
         "desc": "Eventos climaticos extremos causam 340 horas de interrupcao em 2024.", "date": "02/05", "time": "10:00"},
        {"icon": "\U0001F525", "title": "Incendios em galpoes industriais sobem 28%",
         "desc": "Ondas de calor e baixa umidade ampliam risco em areas logisticas.", "date": "01/05", "time": "15:30"},
        {"icon": "\U0001F6E0", "title": "ABNT revisa normas de resistencia estrutural ao vento",
         "desc": "Novos padroes para coberturas industriais em regioes de alta pluviometria.", "date": "01/05", "time": "09:00"},
    ],
    "infraestrutura_urbana": [
        {"icon": "\U0001F327", "title": "Alagamentos danificam 340 km de vias em SP",
         "desc": "Prefeitura decreta estado de atencao; obras de drenagem aceleradas.", "date": "03/05", "time": "06:30"},
        {"icon": "\U0001F321", "title": "Ilhas de calor agravam crise hidrica urbana",
         "desc": "Temperatura em areas pavimentadas supera 42 °C no Sudeste.", "date": "02/05", "time": "14:00"},
        {"icon": "\U0001F333", "title": "Queda de arvores interdita 80 ruas apos temporal",
         "desc": "Defesa Civil mobiliza 500 equipes para desobstrucao em BH.", "date": "02/05", "time": "09:00"},
        {"icon": "\U0001F4CA", "title": "Municipios investem R$ 4,2 bi em drenagem urbana",
         "desc": "Programa federal financia obras de controle de enchentes em 120 cidades.", "date": "01/05", "time": "13:00"},
        {"icon": "⚠", "title": "Pontes e viadutos monitorados apos chuvas intensas",
         "desc": "DNIT instala sensores de recalque em 48 estruturas criticas.", "date": "01/05", "time": "10:00"},
    ],
    "hotelaria": [
        {"icon": "\U0001F321", "title": "Calor extremo amplia demanda por hoteis com piscina",
         "desc": "Ocupacao sobe 18% no litoral no pico do verao.", "date": "03/05", "time": "09:00"},
        {"icon": "\U0001F327", "title": "Enchentes cancelem 12 mil reservas no RS",
         "desc": "Setor hoteleiro estima perdas de R$ 90 mi em maio.", "date": "02/05", "time": "15:00"},
        {"icon": "\U0001F4B0", "title": "Seguros contra eventos climaticos crescem 35%",
         "desc": "Hoteis de praia lideram contratacao de apolicies amplas.", "date": "02/05", "time": "11:00"},
        {"icon": "\U0001F4A1", "title": "Consumo de energia em resorts sobe 30% no verao",
         "desc": "Climatizacao e piscinas aquecidas elevam conta de energia.", "date": "01/05", "time": "14:00"},
        {"icon": "\U0001F6E1", "title": "Certificacao sustentavel vira exigencia de redes globais",
         "desc": "Grupos como Marriott e Hilton exigem ESG em novos contratos de franquia.", "date": "01/05", "time": "09:00"},
    ],
    "saude": [
        {"icon": "\U0001F321", "title": "Ondas de calor aumentam internacoes por insolacao",
         "desc": "Hospitais publicos registram alta de 40% em atendimentos termicos.", "date": "03/05", "time": "08:00"},
        {"icon": "\U0001F327", "title": "Enchentes elevam risco de doencas de veiculacao hidrica",
         "desc": "Surtos de leptospirose e hepatite A registrados em 5 estados.", "date": "02/05", "time": "16:00"},
        {"icon": "⚡", "title": "Falta de energia em hospitais preocupa ANS",
         "desc": "Eventos extremos causaram 18 interrupcoes em UTIs em 2024.", "date": "02/05", "time": "10:30"},
        {"icon": "\U0001F4A7", "title": "Seca aumenta concentracao de poluentes no ar",
         "desc": "INCA alerta para alta de 22% em internacoes respiratorias no CO.", "date": "01/05", "time": "15:00"},
        {"icon": "\U0001F6E0", "title": "Ministerio Saude publica protocolo de emergencia climatica",
         "desc": "Unidades de saude devem ter plano de contingencia para eventos extremos.", "date": "01/05", "time": "09:00"},
    ],}


# ══════════════════════════════════════════════════════════════════
#  PAGINA PRINCIPAL
# ══════════════════════════════════════════════════════════════════

class SubsectorPage(QWidget):
    """Dashboard de analise climatica/operacional de um subsetor."""

    back_requested = Signal()
    news_requested = Signal(str, list)  # (subsector_id, keywords)

    def __init__(self, parent=None):
        self._tab_lbls: dict[str, QLabel] = {}
        super().__init__(parent)
        self._current_subsector: str | None = None
        self._current_keywords: list = []
        self._setup_ui()

    # ──────────────────────────────────────────────────────────────
    # Estrutura fixa
    # ──────────────────────────────────────────────────────────────

    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Header + tabs fixos (nao scrollam)
        root.addWidget(self._build_header_block())

        # Area de conteudo scrollavel
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet(
            "QScrollArea { border: none; background-color: transparent; }"
        )

        self._content_widget = QWidget()
        self._content_widget.setStyleSheet(
            f"background-color: {COLORS['bg_primary']};"
        )
        self._content_layout = QVBoxLayout(self._content_widget)
        self._content_layout.setContentsMargins(24, 16, 24, 20)
        self._content_layout.setSpacing(14)
        self._content_layout.addStretch()

        scroll.setWidget(self._content_widget)
        root.addWidget(scroll, 1)

    def _build_header_block(self) -> QFrame:
        """Header fixo: barra de titulo + abas + separador."""
        frame = QFrame()
        frame.setStyleSheet(f"background-color: {COLORS['bg_primary']};")
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        # Titulo
        top = QFrame()
        top.setFixedHeight(56)
        top.setStyleSheet(f"background-color: {COLORS['bg_primary']};")
        tl = QHBoxLayout(top)
        tl.setContentsMargins(24, 0, 24, 0)

        back = QPushButton("← Voltar")
        back.setFlat(True)
        back.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        back.setStyleSheet(
            f"color: {COLORS['text_secondary']}; font-size: 14px; "
            "background: transparent; border: none; padding: 0;"
        )
        back.clicked.connect(self.back_requested.emit)
        tl.addWidget(back)

        tl.addStretch()

        self._header_title_lbl = QLabel("\u26A1\u2002 Energia Elétrica")
        self._header_title_lbl.setStyleSheet(
            f"font-size: 22px; font-weight: bold; "
            f"color: {COLORS['text_primary']}; background: transparent;"
        )
        tl.addWidget(self._header_title_lbl)

        tl.addStretch()
        spacer = QWidget()
        spacer.setFixedWidth(80)
        tl.addWidget(spacer)

        lay.addWidget(top)

        # Abas
        tabs_row = QFrame()
        tabs_row.setFixedHeight(46)
        tabs_row.setStyleSheet(f"background-color: {COLORS['bg_primary']};")
        tr = QHBoxLayout(tabs_row)
        tr.setContentsMargins(24, 0, 24, 0)
        tr.setSpacing(0)

        tr.addStretch()
        for seg_id, name in [("geracao", "Geração"), ("transmissao", "Transmissão"), ("distribuicao", "Distribuição")]:
            lbl = QLabel(name)
            self._tab_lbls[seg_id] = lbl
            self._apply_sp_tab_style(lbl, seg_id == "geracao")
            tr.addWidget(lbl)
        tr.addStretch()
        lay.addWidget(tabs_row)

        # Separador
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(f"background-color: {COLORS['border']}; max-height: 1px;")
        lay.addWidget(sep)

        return frame

    def _apply_sp_tab_style(self, lbl: QLabel, active: bool):
        if active:
            lbl.setStyleSheet(f"""
                color: {COLORS['accent']}; font-size: 14px; font-weight: bold;
                padding: 10px 28px;
                border-bottom: 2px solid {COLORS['accent']};
                background: transparent;
            """)
        else:
            lbl.setStyleSheet(f"""
                color: {COLORS['text_muted']}; font-size: 14px;
                padding: 10px 28px; background: transparent;
            """)

    def _update_tab_indicator(self, segment_id: str):
        for s, lbl in self._tab_lbls.items():
            self._apply_sp_tab_style(lbl, s == segment_id)

    # ──────────────────────────────────────────────────────────────
    # Carregamento do subsetor
    # ──────────────────────────────────────────────────────────────

    def load_subsector(self, subsector_id: str):
        """Reconstroi o dashboard para o subsetor informado."""
        self._current_subsector = subsector_id
        from config.sectors import get_segment_for_subsector, get_sector_for_subsector
        _sector = get_sector_for_subsector(subsector_id)
        if _sector:
            self._header_title_lbl.setText(f"{_sector['icon']}  {_sector['name']}")
        if _sector and _sector["id"] == "energia":
            self._update_tab_indicator(get_segment_for_subsector(subsector_id))
        else:
            self._update_tab_indicator("")
        config = get_dashboard_config(subsector_id)
        if not config:
            return
        self._current_keywords = config.get("news_keywords", [])

        # Limpar layout anterior
        while self._content_layout.count():
            item = self._content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Buscar dados reais (com fallback interno)
        data = self._fetch_data(subsector_id)

        # ── Sub-header do segmento ───────────────────────────────
        self._content_layout.addWidget(
            self._build_subheader(config)
        )

        # ── Commodity strip (transmissão e distribuição) ─────────
        from src.data.commodity_client import SUBSECTOR_COMMODITIES
        if SUBSECTOR_COMMODITIES.get(subsector_id):
            from src.ui.components.commodity_strip import CommodityStrip
            self._commodity_strip = CommodityStrip(subsector_id)
            self._content_layout.addWidget(self._commodity_strip)

        # ── Linha superior: metricas | grafico 1 | grafico 2 ────
        top_row = QHBoxLayout()
        top_row.setSpacing(14)

        metrics = self._build_metrics_block(config, data)
        metrics.setMinimumHeight(320)
        top_row.addWidget(metrics, 22)

        for chart_cfg in config["main_risk_charts"]:
            chart_block = self._build_chart_block(chart_cfg, data)
            chart_block.setMinimumHeight(320)
            top_row.addWidget(chart_block, 28)

        self._content_layout.addLayout(top_row)

        # ── Linha inferior: resumo | cards sec. | noticias ───────
        bot_row = QHBoxLayout()
        bot_row.setSpacing(14)

        summary = self._build_summary_block(config, data)
        summary.setMinimumHeight(290)
        bot_row.addWidget(summary, 22)

        sec_cards = self._build_secondary_cards(config, data)
        sec_cards.setMinimumHeight(290)
        bot_row.addWidget(sec_cards, 28)

        news = self._build_news_block(subsector_id)
        news.setMinimumHeight(290)
        bot_row.addWidget(news, 28)

        self._content_layout.addLayout(bot_row)

        # ── Barra inferior: alertas + botoes ─────────────────────
        self._content_layout.addWidget(
            self._build_bottom_bar(config, data)
        )

    # ──────────────────────────────────────────────────────────────
    # Busca de dados
    # ──────────────────────────────────────────────────────────────

    def _fetch_data(self, subsector_id: str) -> dict:
        """Busca dados reais relevantes para o subsetor (cache ja ativo)."""
        from src.data.ons_extended import get_all_ons_metrics

        data: dict = {}

        # ── Dados climaticos ────────────────────────────────────────
        location = "nordeste" if subsector_id in ("eolica", "solar") else "sudeste"
        weather = data_loader.get_weather_timeseries(location=location, days=365)
        if not weather.empty:
            data["weather"] = weather
            data["location"] = location

            # Nebulosidade (solar)
            if "cloud_cover_mean" in weather.columns:
                data["cloud_cover"] = f"{weather['cloud_cover_mean'].tail(7).mean():.0f}%"

            # Estresse hidrico (biomassa): ET0 / precipitacao
            if ("et0_fao_evapotranspiration" in weather.columns
                    and "precipitation_sum" in weather.columns):
                et0 = weather["et0_fao_evapotranspiration"].tail(30).mean()
                precip = max(weather["precipitation_sum"].tail(30).mean(), 0.1)
                data["water_stress"] = f"{(et0 / precip):.2f}".replace(".", ",")

        # ── ONS: capacidade, geracao e fator de capacidade ─────────
        try:
            ons = get_all_ons_metrics()
            data.update(ons)
        except Exception:
            pass  # mantem fallback_value nos cards

        # ── Hidreletrica: ENA, EAR, GSF e Vertimento ──────────────
        if subsector_id == "hidreletrica":
            ena = data_loader.get_ena_timeseries(days=365)
            ear = data_loader.get_ear_timeseries(subsistema="Sudeste", days=365)
            if not ena.empty:
                data["ena"] = ena
                if "ena_mwmed" in ena.columns:
                    data["ena_mwmed"] = f"{ena['ena_mwmed'].tail(7).mean():,.0f}".replace(",", ".")
            if not ear.empty:
                data["ear"] = ear
                latest_ear = ear["ear_pct"].iloc[-1]
                data["ear_pct"] = f"{latest_ear:.1f}".replace(".", ",")
                if len(ear) > 8:
                    delta = latest_ear - ear["ear_pct"].iloc[-8]
                    arrow = "\u25BC" if delta < 0 else "\u25B2"
                    data["ear_variation"] = f"{arrow} {abs(delta):.1f} p.p."

            # Vertimento ONS (energia-vertida-turbinavel)
            try:
                from src.data.ons_extended import fetch_vertimento_pct
                vert_pct = fetch_vertimento_pct()
                if vert_pct is not None:
                    data["vertimento_pct"] = f"{vert_pct:.1f}%".replace(".", ",")
            except Exception:
                pass

        # ── Biomassa: focos de queimada INPE ───────────────────────
        if subsector_id == "biomassa":
            try:
                from src.data.inpe_client import fetch_fire_spots
                focos = fetch_fire_spots()
                if focos is not None:
                    # Focos nos biomas de cana (Cerrado + Mata Atlântica + Caatinga)
                    total = focos.get("total_cana") or focos.get("total_br")
                    if total is not None:
                        data["fire_spots"] = f"{total:,}".replace(",", ".")
                    risk = focos.get("avg_fire_risk")
                    if risk is not None:
                        data["fire_risk"] = f"{risk * 100:.0f}%"
            except Exception:
                pass

        return data

    # ──────────────────────────────────────────────────────────────
    # Blocos de UI
    # ──────────────────────────────────────────────────────────────

    def _build_subheader(self, config: dict) -> QFrame:
        """Barra com icone + nome do segmento + badge + data."""
        frame = QFrame()
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['bg_secondary']};
                border: 1px solid {COLORS['border']};
                border-radius: 10px;
            }}
        """)
        frame.setFixedHeight(54)
        lay = QHBoxLayout(frame)
        lay.setContentsMargins(16, 0, 20, 0)
        lay.setSpacing(12)

        # Icone em circulo
        icon_frame = QFrame()
        icon_frame.setFixedSize(36, 36)
        color = config.get("accent_color", COLORS["accent"])
        icon_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {color}30;
                border-radius: 18px;
                border: none;
            }}
        """)
        il = QVBoxLayout(icon_frame)
        il.setContentsMargins(0, 0, 0, 0)
        il_lbl = QLabel(config.get("icon", ""))
        il_lbl.setFont(QFont(".AppleSystemUIFont", 16))
        il_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        il_lbl.setStyleSheet("background: transparent;")
        il.addWidget(il_lbl)
        lay.addWidget(icon_frame)

        # Nome
        name_lbl = QLabel(config.get("title", ""))
        name_lbl.setStyleSheet(
            f"font-size: 18px; font-weight: bold; "
            f"color: {COLORS['text_primary']}; background: transparent;"
        )
        lay.addWidget(name_lbl)

        # Badge "Subsetor ativo"
        badge = QLabel("\u2022  Subsetor ativo")
        badge.setStyleSheet(f"""
            color: {COLORS['success']};
            background-color: {COLORS['success']}22;
            border: 1px solid {COLORS['success']}44;
            border-radius: 10px;
            font-size: 11px;
            padding: 2px 10px;
        """)
        lay.addWidget(badge)

        lay.addStretch()

        date_str = date.today().strftime("%d/%m/%Y")
        date_lbl = QLabel(f"Dados referentes à data de {date_str}  \U0001F4C5")
        date_lbl.setStyleSheet(
            f"color: {COLORS['text_muted']}; font-size: 12px; background: transparent;"
        )
        lay.addWidget(date_lbl)

        return frame

    # ── Metricas operacionais (sup. esq.) ─────────────────────────

    def _build_metrics_block(self, config: dict, data: dict) -> QFrame:
        """2×2 grid de metricas operacionais do segmento."""
        frame = _card_frame()
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(16, 14, 16, 14)
        lay.setSpacing(8)

        lbl = QLabel("Principais variáveis do segmento")
        lbl.setStyleSheet(
            f"font-size: 13px; font-weight: bold; "
            f"color: {COLORS['text_secondary']}; background: transparent;"
        )
        lay.addWidget(lbl)

        grid = QGridLayout()
        grid.setSpacing(8)

        for i, card_cfg in enumerate(config["operational_cards"][:4]):
            # Substituir valores reais onde disponivel
            value = card_cfg["fallback_value"]
            variation = card_cfg.get("fallback_variation", "")

            data_key = card_cfg.get("data_key", "")
            if data_key in data:
                value = str(data[data_key])
            if f"{data_key}_variation" in data:
                variation = data[f"{data_key}_variation"]

            widget = self._make_metric_card(card_cfg, value, variation, config.get("accent_color", COLORS["accent"]))
            grid.addWidget(widget, i // 2, i % 2)

        lay.addLayout(grid)
        return frame

    def _make_metric_card(self, cfg: dict, value: str, variation: str, accent: str) -> QFrame:
        frame = QFrame()
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['bg_primary']};
                border: 1px solid {COLORS['border']};
                border-radius: 8px;
            }}
        """)
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(4)

        # Icone + label na mesma linha
        top = QHBoxLayout()
        top.setSpacing(8)

        icon_frame = QFrame()
        icon_frame.setFixedSize(28, 28)
        icon_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {accent}28;
                border-radius: 14px;
                border: none;
            }}
        """)
        il = QVBoxLayout(icon_frame)
        il.setContentsMargins(0, 0, 0, 0)
        icon_lbl = QLabel(cfg.get("icon", ""))
        icon_lbl.setFont(QFont(".AppleSystemUIFont", 12))
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_lbl.setStyleSheet("background: transparent;")
        il.addWidget(icon_lbl)
        top.addWidget(icon_frame)

        lbl = QLabel(cfg["label"])
        lbl.setStyleSheet(
            f"color: {COLORS['text_muted']}; font-size: 11px; background: transparent;"
        )
        top.addWidget(lbl, 1)
        lay.addLayout(top)

        # Valor + unidade
        val_row = QHBoxLayout()
        val_row.setSpacing(4)
        val_lbl = QLabel(value)
        val_lbl.setStyleSheet(
            f"font-size: 20px; font-weight: bold; "
            f"color: {COLORS['text_primary']}; background: transparent;"
        )
        val_row.addWidget(val_lbl)

        unit = cfg.get("unit", "")
        if unit:
            unit_lbl = QLabel(unit)
            unit_lbl.setStyleSheet(
                f"color: {COLORS['text_muted']}; font-size: 12px; background: transparent;"
            )
            val_row.addWidget(unit_lbl)
        val_row.addStretch()
        lay.addLayout(val_row)

        # Variacao
        if variation:
            down = any(c in variation for c in ["\u25BC", "-"])
            var_color = COLORS["danger"] if down else (
                COLORS["text_muted"] if "Estavel" in variation or "\u2014" in variation
                else COLORS["success"]
            )
            var_lbl = QLabel(variation)
            var_lbl.setStyleSheet(
                f"color: {var_color}; font-size: 11px; "
                f"font-weight: bold; background: transparent;"
            )
            lay.addWidget(var_lbl)

            vs_lbl = QLabel("vs mês anterior")
            vs_lbl.setStyleSheet(
                f"color: {COLORS['text_muted']}; font-size: 10px; background: transparent;"
            )
            lay.addWidget(vs_lbl)

        return frame

    # ── Graficos de risco (sup. centro e dir.) ────────────────────

    def _build_chart_block(self, chart_cfg: dict, data: dict) -> QFrame:
        """Frame com titulo + subtitulo + grafico Plotly."""
        frame = _card_frame()
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(16, 14, 16, 10)
        lay.setSpacing(4)

        # Cabecalho: titulo | valor de variacao
        header = QHBoxLayout()
        title_lbl = QLabel(chart_cfg["title"])
        title_lbl.setStyleSheet(
            f"font-size: 14px; font-weight: bold; "
            f"color: {COLORS['text_primary']}; background: transparent;"
        )
        header.addWidget(title_lbl)
        header.addStretch()

        # Calcula variacao dinamicamente
        var_val, var_label = self._compute_chart_variation(chart_cfg, data)
        if var_val:
            var_lbl = QLabel(var_val)
            is_neg = "-" in var_val or "\u25BC" in var_val
            var_lbl.setStyleSheet(
                f"font-size: 14px; font-weight: bold; "
                f"color: {'#EF5350' if is_neg else '#66BB6A'}; background: transparent;"
            )
            header.addWidget(var_lbl)

        lay.addLayout(header)

        # Subtitulo + "vs media"
        sub_row = QHBoxLayout()
        sub_lbl = QLabel(chart_cfg["subtitle"])
        sub_lbl.setStyleSheet(
            f"color: {COLORS['text_muted']}; font-size: 11px; background: transparent;"
        )
        sub_row.addWidget(sub_lbl)
        sub_row.addStretch()
        if var_label:
            ref_lbl = QLabel(var_label)
            ref_lbl.setStyleSheet(
                f"color: {COLORS['text_muted']}; font-size: 11px; background: transparent;"
            )
            sub_row.addWidget(ref_lbl)
        lay.addLayout(sub_row)

        # Grafico
        chart = ChartWidget(min_height=260)
        fig = self._build_chart_figure(chart_cfg, data)
        if fig is not None:
            fig.update_layout(template=PLOTLY_TEMPLATE)
            chart.set_figure(fig)
        lay.addWidget(chart, 1)

        # Footer com fonte do dado
        from datetime import date as _date
        footer = QFrame()
        footer.setStyleSheet(f"""
            QFrame {{
                background:{COLORS['bg_primary']};
                border-top:1px solid {COLORS['border']};
                border-radius:0 0 10px 10px;
            }}
        """)
        f_lay = QHBoxLayout(footer)
        f_lay.setContentsMargins(12, 4, 12, 4)
        f_lay.setSpacing(6)

        icon_lbl = QLabel("📊")
        icon_lbl.setStyleSheet("background:transparent; font-size:11px;")
        f_lay.addWidget(icon_lbl)

        source_text = _chart_source_label(chart_cfg)
        src_lbl = QLabel(source_text)
        src_lbl.setStyleSheet(
            f"font-size:10px; color:{COLORS['text_muted']}; background:transparent;"
        )
        f_lay.addWidget(src_lbl, 1)

        date_lbl = QLabel(_date.today().strftime("Ref.: %d/%m/%Y"))
        date_lbl.setStyleSheet(
            f"font-size:10px; color:{COLORS['text_muted']}; background:transparent;"
        )
        f_lay.addWidget(date_lbl)

        lay.addWidget(footer)

        return frame

    def _compute_chart_variation(self, chart_cfg: dict, data: dict):
        """Calcula valor de variacao para o cabecalho do grafico."""
        try:
            chart_type = chart_cfg["chart_type"]
            var = chart_cfg.get("weather_var")
            weather = data.get("weather")

            if chart_type == "bar_anomaly" and weather is not None and var in weather.columns:
                vals = weather[var]
                mean = vals.mean()
                last30 = vals.tail(30).mean()
                pct = (last30 - mean) / mean * 100 if mean else 0
                arrow = "\u25BC" if pct < 0 else "\u25B2"
                return f"{arrow} {abs(pct):.1f}%", "vs média histórica"

            if chart_type in ("line_with_mean", "line_with_threshold", "cumulative") and weather is not None and var in weather.columns:
                vals = weather[var]
                transform = chart_cfg.get("transform")
                if transform == "div_3.6":
                    vals = vals / 3.6
                mean = vals.mean()
                last7 = vals.tail(7).mean()
                pct = (last7 - mean) / mean * 100 if mean else 0
                arrow = "\u25BC" if pct < 0 else "\u25B2"
                return f"{arrow} {abs(pct):.1f}%", "vs média histórica"

            if chart_type == "bar_with_line":
                ena = data.get("ena")
                if ena is not None and "ena_pct_mlt" in ena.columns:
                    last = ena["ena_pct_mlt"].tail(30).mean()
                    diff = last - 100
                    arrow = "\u25BC" if diff < 0 else "\u25B2"
                    return f"{arrow} {abs(diff):.1f}%", "vs média histórica"

        except Exception:
            pass
        return "", ""

    def _build_chart_figure(self, chart_cfg: dict, data: dict):
        """Constroi a figura Plotly de acordo com o tipo de grafico."""
        chart_type = chart_cfg["chart_type"]
        color = chart_cfg["color"]
        var = chart_cfg.get("weather_var")
        weather = data.get("weather")

        if weather is None:
            weather = data_loader._generate_sample_weather(365)

        try:
            if chart_type == "bar_anomaly":
                return self._fig_bar_anomaly(weather, var, color)
            if chart_type == "bar_with_line":
                return self._fig_ena_bar(data.get("ena"), color)
            if chart_type == "line_with_mean":
                return self._fig_line_mean(weather, var, color, chart_cfg.get("transform"))
            if chart_type == "volatility":
                return self._fig_volatility(weather, var, color)
            if chart_type == "cumulative":
                return self._fig_cumulative(weather, var, color)
            if chart_type == "line_with_threshold":
                return self._fig_line_threshold(weather, var, color, chart_cfg.get("threshold", 35))
        except Exception:
            pass
        return go.Figure()

    # ── Builders de figuras Plotly ────────────────────────────────

    # Nomes amigaveis PT-BR para variaveis tecnicas
    _VAR_LABELS = {
        "precipitation_sum":          "Precipitação (mm)",
        "temperature_2m_mean":        "Temperatura (°C)",
        "temperature_2m_max":         "Temp. Máxima (°C)",
        "wind_speed_10m_max":         "Vel. Vento (m/s)",
        "shortwave_radiation_sum":    "Irradiação (kWh/m²)",
        "relative_humidity_2m_mean":  "Umidade Relativa (%)",
        "cloud_cover_mean":           "Nebulosidade (%)",
        "et0_fao_evapotranspiration": "Evapotranspiração (mm)",
        "ena_pct_mlt":                "ENA (% da MLT)",
        "ear_pct":                    "EAR (%)",
    }

    _XAXIS_DATE = dict(
        tickformat="%b/%y",
        tickfont=dict(size=10),
        showgrid=False,
    )

    def _base_layout(self, height=260, yaxis_title="") -> dict:
        return dict(
            height=height,
            margin=dict(l=42, r=16, t=8, b=36),
            showlegend=True,
            legend=dict(
                orientation="h", yanchor="bottom", y=1.02,
                xanchor="right", x=1,
                font=dict(size=10),
            ),
            yaxis=dict(title=yaxis_title, tickfont=dict(size=10)),
            xaxis=self._XAXIS_DATE,
        )

    def _var_label(self, var: str) -> str:
        return self._VAR_LABELS.get(var, var.replace("_", " ").title())

    def _fig_bar_anomaly(self, df, var, color):
        if var not in df.columns:
            return go.Figure()
        mean = df[var].mean()
        anomaly_pct = ((df[var] - mean) / mean * 100).clip(-80, 80)
        ma30 = anomaly_pct.rolling(30, min_periods=7).mean()
        bar_colors = [color if v >= 0 else "#EF5350" for v in anomaly_pct]

        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=df["date"], y=anomaly_pct,
            marker_color=bar_colors,
            name="Anomalia diária",
            marker_line_width=0,
            hovertemplate="%{x|%d/%m/%Y}<br>Anomalia: %{y:.1f}%<extra></extra>",
        ))
        fig.add_trace(go.Scatter(
            x=df["date"], y=ma30,
            line=dict(color="#FF8C00", width=2),
            name="Média móvel 30d",
            hovertemplate="%{x|%d/%m/%Y}<br>Média 30d: %{y:.1f}%<extra></extra>",
        ))
        fig.add_hline(y=0, line_color=COLORS["border"], line_width=1)
        fig.update_layout(**self._base_layout(yaxis_title="Anomalia (%)"))
        return fig

    def _fig_ena_bar(self, ena_df, color):
        if ena_df is None or ena_df.empty or "ena_pct_mlt" not in ena_df.columns:
            return go.Figure()
        df = ena_df.copy()
        df["month"] = df["date"].dt.to_period("M")
        monthly = df.groupby("month")["ena_pct_mlt"].mean().reset_index()
        # Formatar mês em PT-BR: "jan/25", "fev/25", ...
        _MESES = ["jan","fev","mar","abr","mai","jun","jul","ago","set","out","nov","dez"]
        monthly["month_str"] = monthly["month"].apply(
            lambda p: f"{_MESES[p.month - 1]}/{str(p.year)[2:]}"
        )
        monthly = monthly.tail(12)

        bar_colors = [
            "#EF5350" if v < 70 else ("#F5A623" if v < 100 else color)
            for v in monthly["ena_pct_mlt"]
        ]

        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=monthly["month_str"], y=monthly["ena_pct_mlt"],
            marker_color=bar_colors, name="ENA % MLT",
            hovertemplate="%{x}<br>ENA: %{y:.1f}% da MLT<extra></extra>",
        ))
        fig.add_trace(go.Scatter(
            x=monthly["month_str"],
            y=[100] * len(monthly),
            line=dict(color=COLORS["text_muted"], width=1.5, dash="dash"),
            name="Média histórica (100%)",
            mode="lines",
            hoverinfo="skip",
        ))
        fig.update_layout(**self._base_layout(yaxis_title="% da MLT"),
                          xaxis=dict(tickfont=dict(size=10), showgrid=False))
        return fig

    def _fig_line_mean(self, df, var, color, transform=None):
        if var not in df.columns:
            return go.Figure()
        vals = df[var].copy()
        if transform == "div_3.6":
            vals = vals / 3.6
        mean = vals.mean()
        label = self._var_label(var)
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df["date"], y=vals,
            mode="lines",
            line=dict(color=color, width=2),
            fill="tozeroy",
            fillcolor=_rgba(color, 0.12),
            name=label,
            hovertemplate="%{x|%d/%m/%Y}<br>" + label.split("(")[0].strip() + ": %{y:.1f}<extra></extra>",
        ))
        fig.add_hline(
            y=mean, line_dash="dash", line_color=COLORS["text_muted"],
            annotation_text=f"Média: {mean:.1f}",
            annotation_font_color=COLORS["text_muted"],
            annotation_font_size=11,
        )
        fig.update_layout(**self._base_layout(), showlegend=False)
        return fig

    def _fig_volatility(self, df, var, color):
        if var not in df.columns:
            return go.Figure()
        std7 = df[var].rolling(7, min_periods=3).std()
        label = self._var_label(var).split("(")[0].strip()
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=df["date"], y=std7,
            marker_color=color, name=f"Variabilidade 7d — {label}",
            hovertemplate="%{x|%d/%m/%Y}<br>Desvio-padrão: %{y:.2f}<extra></extra>",
        ))
        fig.update_layout(**self._base_layout(yaxis_title="Desvio-padrão (7d)"), showlegend=False)
        return fig

    def _fig_cumulative(self, df, var, color):
        if var not in df.columns:
            return go.Figure()
        cumsum = df[var].cumsum()
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df["date"], y=cumsum,
            mode="lines",
            line=dict(color=color, width=2),
            fill="tozeroy",
            fillcolor=_rgba(color, 0.16),
            name="Acumulado no período",
            hovertemplate="%{x|%d/%m/%Y}<br>Acumulado: %{y:.1f} mm<extra></extra>",
        ))
        fig.update_layout(**self._base_layout(yaxis_title="mm acumulado"), showlegend=False)
        return fig

    def _fig_line_threshold(self, df, var, color, threshold):
        if var not in df.columns:
            return go.Figure()
        vals = df[var]
        label = self._var_label(var)
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df["date"], y=vals,
            mode="lines",
            line=dict(color=color, width=2),
            name=label,
            hovertemplate="%{x|%d/%m/%Y}<br>" + label.split("(")[0].strip() + ": %{y:.1f}<extra></extra>",
        ))
        fig.add_hline(
            y=threshold, line_dash="dash", line_color="#EF5350",
            annotation_text=f"Limite crítico: {threshold}",
            annotation_font_color="#EF5350",
            annotation_font_size=11,
        )
        fig.update_layout(**self._base_layout(), showlegend=False)
        return fig

    # ── Resumo / Sensibilidade (inf. esq.) ───────────────────────

    def _build_summary_block(self, config: dict, data: dict = None) -> QFrame:
        """Bloco de resumo executivo - badge de exposicao + insights + dados ao vivo."""
        frame = _card_frame()
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(16, 14, 16, 14)
        lay.setSpacing(6)

        summary_cfg = config.get("climate_summary", {})
        dynamic_level = self._compute_exposure_level(config, data or {})
        if dynamic_level:
            summary_cfg = dict(summary_cfg)
            summary_cfg["exposure_level"] = dynamic_level

        level = summary_cfg.get("exposure_level", "Media")
        badge_color = (
            "#EF5350" if level in ("Alta", "Muito Alta")
            else "#FFA726" if "Media" in level
            else "#66BB6A"
        )
        accent = config.get("accent_color", COLORS["accent"])

        # Cabecalho: titulo + badge de exposicao
        header = QHBoxLayout()
        title_lbl = QLabel("Resumo do Segmento")
        _tp = COLORS["text_primary"]
        title_lbl.setStyleSheet(
            f"font-size: 14px; font-weight: bold; color: {_tp}; background: transparent;"
        )
        header.addWidget(title_lbl)
        header.addStretch()

        badge = QLabel(f"●  {level}")
        badge.setStyleSheet(f"""
            color: {badge_color};
            background-color: {badge_color}18;
            border: 1px solid {badge_color}55;
            border-radius: 10px;
            font-size: 11px; font-weight: bold;
            padding: 3px 12px;
        """)
        header.addWidget(badge)
        lay.addLayout(header)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        _bd = COLORS["border"]
        sep.setStyleSheet(f"background-color: {_bd}; max-height: 1px; margin: 2px 0;")
        lay.addWidget(sep)

        insights = summary_cfg.get("insights", [])
        items = summary_cfg.get("items", [])
        _ts = COLORS["text_secondary"]

        if insights:
            for insight in insights[:4]:
                row = QHBoxLayout()
                row.setSpacing(8)
                dot = QLabel("•")
                dot.setStyleSheet(f"color: {accent}; font-size: 15px; background: transparent;")
                dot.setAlignment(Qt.AlignmentFlag.AlignTop)
                dot.setFixedWidth(12)
                row.addWidget(dot)
                txt = QLabel(insight)
                txt.setStyleSheet(f"color: {_ts}; font-size: 12px; background: transparent;")
                txt.setWordWrap(True)
                row.addWidget(txt, 1)
                lay.addLayout(row)
        elif items:
            for item in items[:4]:
                row = QHBoxLayout()
                row.setSpacing(8)
                dot = QLabel("•")
                dot.setStyleSheet(f"color: {accent}; font-size: 15px; background: transparent;")
                dot.setAlignment(Qt.AlignmentFlag.AlignTop)
                dot.setFixedWidth(12)
                row.addWidget(dot)
                lbl_txt = QLabel(f"<b>{item['label']}:</b> {item['value']}")
                lbl_txt.setTextFormat(Qt.TextFormat.RichText)
                lbl_txt.setStyleSheet(f"color: {_ts}; font-size: 12px; background: transparent;")
                lbl_txt.setWordWrap(True)
                row.addWidget(lbl_txt, 1)
                lay.addLayout(row)

        lay.addStretch()

        live = self._summary_live_pills(data or {})
        if live:
            pills_row = QHBoxLayout()
            pills_row.setSpacing(8)
            _tm = COLORS["text_muted"]
            _bg = COLORS["bg_primary"]
            _br = COLORS["border"]
            for pill_cfg in live:
                pill = QLabel(f"{pill_cfg['icon']}  {pill_cfg['label']}: {pill_cfg['value']}")
                pill.setStyleSheet(f"""
                    color: {_tm};
                    background-color: {_bg};
                    border: 1px solid {_br};
                    border-radius: 8px;
                    font-size: 11px;
                    padding: 3px 10px;
                """)
                pills_row.addWidget(pill)
            pills_row.addStretch()
            lay.addLayout(pills_row)

        return frame

    def _summary_live_pills(self, data: dict) -> list[dict]:
        """Retorna ate 3 metricas ao vivo para as pills do Resumo."""
        pills = []
        weather = data.get("weather")
        if weather is not None:
            if "temperature_2m_mean" in weather.columns:
                v = weather["temperature_2m_mean"].tail(7).mean()
                pills.append({"icon": "\U0001F321", "label": "Temp. 7d", "value": f"{v:.1f} °C"})
            if "precipitation_sum" in weather.columns:
                v = weather["precipitation_sum"].tail(7).sum()
                pills.append({"icon": "\U0001F327", "label": "Chuva 7d", "value": f"{v:.0f} mm"})
        ear_pct = data.get("ear_pct")
        if ear_pct:
            pills.append({"icon": "\U0001F4A7", "label": "EAR", "value": f"{ear_pct}%"})
        return pills[:3]
    def _compute_exposure_level(self, config: dict, data: dict) -> str | None:
        """
        Calcula o nivel de exposicao climatica dinamicamente a partir dos dados reais.
        Retorna string como "Alta", "Media", "Baixa" ou None (manter valor do config).
        """
        try:
            weather = data.get("weather")
            subsector = self._current_subsector or ""

            score = 0  # 0-100, maior = mais risco

            # Hidreletrica: EAR + anomalia de precipitacao
            if subsector == "hidreletrica":
                ear = data.get("ear")
                if ear is not None and "ear_pct" in ear.columns:
                    pct = float(ear["ear_pct"].iloc[-1])
                    score += 80 if pct < 30 else (50 if pct < 55 else (25 if pct < 70 else 10))
                if weather is not None and "precipitation_sum" in weather.columns:
                    vals = weather["precipitation_sum"]
                    anomaly = (vals.tail(30).mean() - vals.mean()) / max(vals.mean(), 0.1) * 100
                    score += 30 if anomaly < -25 else (15 if anomaly < -10 else 0)
                score = min(score, 100)

            # Eolica: variabilidade do vento
            elif subsector == "eolica":
                if weather is not None and "wind_speed_10m_max" in weather.columns:
                    w = weather["wind_speed_10m_max"]
                    avg7 = w.tail(7).mean()
                    score += 60 if avg7 < 3 else (35 if avg7 < 5 else (15 if avg7 < 7 else 5))
                    std7 = w.tail(30).std()
                    score += 20 if std7 > 5 else (10 if std7 > 3 else 0)
                score = min(score, 100)

            # Solar: nebulosidade
            elif subsector == "solar":
                if weather is not None and "cloud_cover_mean" in weather.columns:
                    cloud = weather["cloud_cover_mean"].tail(7).mean()
                    score += 60 if cloud > 75 else (35 if cloud > 55 else (15 if cloud > 35 else 5))
                if weather is not None and "temperature_2m_mean" in weather.columns:
                    temp = weather["temperature_2m_mean"].tail(7).mean()
                    score += 20 if temp > 38 else (10 if temp > 35 else 0)
                score = min(score, 100)

            # Termoeletrica: temperatura (demanda) + ET0 (agua)
            elif subsector == "termoeletrica":
                if weather is not None and "temperature_2m_mean" in weather.columns:
                    temp = weather["temperature_2m_mean"].tail(7).mean()
                    score += 60 if temp > 38 else (35 if temp > 33 else (15 if temp > 28 else 5))
                score = min(score, 100)

            # Biomassa: estresse hidrico
            elif subsector == "biomassa":
                ws = data.get("water_stress")
                if ws:
                    try:
                        v = float(str(ws).replace(",", "."))
                        score += 70 if v > 3 else (45 if v > 2 else (20 if v > 1 else 5))
                    except (ValueError, TypeError):
                        pass
                score = min(score, 100)

            else:
                return None  # nuclear e outros: manter config

            if score >= 70:
                return "Alta"
            elif score >= 45:
                return "Media-Alta"
            elif score >= 25:
                return "Media"
            else:
                return "Baixa"
        except Exception:
            return None

    # ── Cards secundarios 2×2 (inf. centro) ──────────────────────

    def _build_secondary_cards(self, config: dict, data: dict) -> QFrame:
        """Grade 2×2 de indicadores de risco complementares."""
        frame = _card_frame()
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(16, 14, 16, 14)
        lay.setSpacing(8)

        title_lbl = QLabel("Indicadores complementares de risco")
        title_lbl.setStyleSheet(
            f"font-size: 13px; font-weight: bold; "
            f"color: {COLORS['text_secondary']}; background: transparent;"
        )
        lay.addWidget(title_lbl)

        grid = QGridLayout()
        grid.setSpacing(8)

        accent = config.get("accent_color", COLORS["accent"])
        weather = data.get("weather")

        for i, card_cfg in enumerate(config.get("secondary_risk_cards", [])[:4]):
            value = card_cfg["fallback_value"]
            variation = card_cfg["fallback_variation"]

            # Tentar pegar valor real do weather
            data_key = card_cfg.get("data_key", "")
            if weather is not None and data_key == "temperature" and "temperature_2m_mean" in weather.columns:
                value = f"{weather['temperature_2m_mean'].tail(7).mean():.1f}"
                mean = weather["temperature_2m_mean"].mean()
                diff = weather["temperature_2m_mean"].tail(7).mean() - mean
                variation = f"\u25B2 {abs(diff):.1f} \u00B0C" if diff > 0 else f"\u25BC {abs(diff):.1f} \u00B0C"
            elif weather is not None and data_key == "humidity" and "relative_humidity_2m_mean" in weather.columns:
                value = f"{weather['relative_humidity_2m_mean'].tail(7).mean():.0f}%"

            widget = self._make_secondary_card(card_cfg, value, variation, accent)
            grid.addWidget(widget, i // 2, i % 2)

        lay.addLayout(grid, 1)
        return frame

    def _make_secondary_card(self, cfg: dict, value: str, variation: str, accent: str) -> QFrame:
        frame = QFrame()
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['bg_primary']};
                border: 1px solid {COLORS['border']};
                border-radius: 8px;
            }}
        """)
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(3)

        lbl = QLabel(cfg["label"])
        lbl.setStyleSheet(
            f"color: {COLORS['text_secondary']}; font-size: 12px; "
            f"font-weight: bold; background: transparent;"
        )
        lay.addWidget(lbl)

        sublbl = QLabel(cfg["sublabel"])
        sublbl.setStyleSheet(
            f"color: {COLORS['text_muted']}; font-size: 10px; background: transparent;"
        )
        lay.addWidget(sublbl)

        val_row = QHBoxLayout()
        val_lbl = QLabel(value)
        val_lbl.setStyleSheet(
            f"font-size: 22px; font-weight: bold; "
            f"color: {COLORS['text_primary']}; background: transparent;"
        )
        val_row.addWidget(val_lbl)
        val_row.addStretch()
        lay.addLayout(val_row)

        down = any(c in variation for c in ["\u25BC", "-"])
        var_color = (
            COLORS["danger"] if down and "Estavel" not in variation
            else COLORS["success"] if not down and "Estavel" not in variation
            else COLORS["text_muted"]
        )
        var_lbl = QLabel(variation)
        var_lbl.setStyleSheet(
            f"color: {var_color}; font-size: 11px; font-weight: bold; background: transparent;"
        )
        lay.addWidget(var_lbl)

        ref = cfg.get("variation_label", "")
        if ref:
            ref_lbl = QLabel(ref)
            ref_lbl.setStyleSheet(
                f"color: {COLORS['text_muted']}; font-size: 10px; background: transparent;"
            )
            lay.addWidget(ref_lbl)

        return frame

    # ── Painel de noticias (inf. dir.) ────────────────────────────

    def _build_news_block(self, subsector_id: str) -> QFrame:
        """Lista de noticias relacionadas ao segmento."""
        frame = _card_frame()
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(16, 14, 16, 10)
        lay.setSpacing(0)

        # Cabecalho
        header = QHBoxLayout()
        title_lbl = QLabel("Notícias")
        title_lbl.setStyleSheet(
            f"font-size: 14px; font-weight: bold; "
            f"color: {COLORS['text_primary']}; background: transparent;"
        )
        header.addWidget(title_lbl)
        header.addStretch()
        ver_btn = QPushButton("Ver todas  \u2197")
        ver_btn.setFlat(True)
        ver_btn.setStyleSheet(
            f"color: {COLORS['accent']}; font-size: 12px; "
            "background: transparent; border: none; padding: 0;"
        )
        ver_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        header.addWidget(ver_btn)
        lay.addLayout(header)

        lay.addSpacing(8)

        # Separador
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(f"background-color: {COLORS['border']}; max-height: 1px;")
        lay.addWidget(sep)

        # Itens de noticia
        news_list = _NEWS.get(subsector_id, [])
        for news in news_list[:5]:
            item = self._make_news_item(news)
            lay.addWidget(item)

            sep2 = QFrame()
            sep2.setFrameShape(QFrame.Shape.HLine)
            sep2.setStyleSheet(
                f"background-color: {COLORS['border']}; max-height: 1px;"
            )
            lay.addWidget(sep2)

        lay.addStretch()
        return frame

    def _make_news_item(self, news: dict) -> QFrame:
        frame = QFrame()
        frame.setStyleSheet("background: transparent;")
        frame.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        lay = QHBoxLayout(frame)
        lay.setContentsMargins(0, 8, 0, 8)
        lay.setSpacing(10)

        icon_lbl = QLabel(news.get("icon", "\U0001F4F0"))
        icon_lbl.setFont(QFont(".AppleSystemUIFont", 16))
        icon_lbl.setFixedWidth(28)
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignTop)
        icon_lbl.setStyleSheet("background: transparent;")
        lay.addWidget(icon_lbl)

        text_col = QVBoxLayout()
        text_col.setSpacing(2)
        title_lbl = QLabel(news["title"])
        title_lbl.setStyleSheet(
            f"font-size: 12px; font-weight: bold; "
            f"color: {COLORS['text_primary']}; background: transparent;"
        )
        title_lbl.setWordWrap(True)
        text_col.addWidget(title_lbl)
        desc_lbl = QLabel(news["desc"])
        desc_lbl.setStyleSheet(
            f"font-size: 11px; color: {COLORS['text_muted']}; background: transparent;"
        )
        desc_lbl.setWordWrap(True)
        text_col.addWidget(desc_lbl)
        lay.addLayout(text_col, 1)

        dt_col = QVBoxLayout()
        dt_col.setSpacing(2)
        date_lbl = QLabel(news.get("date", ""))
        date_lbl.setStyleSheet(
            f"color: {COLORS['text_muted']}; font-size: 11px; background: transparent;"
        )
        date_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
        time_lbl = QLabel(news.get("time", ""))
        time_lbl.setStyleSheet(
            f"color: {COLORS['text_muted']}; font-size: 11px; background: transparent;"
        )
        time_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
        dt_col.addWidget(date_lbl)
        dt_col.addWidget(time_lbl)
        lay.addLayout(dt_col)

        return frame

    # ── Barra inferior: alertas + botoes ─────────────────────────

    def _build_bottom_bar(self, config: dict, data: dict) -> QFrame:
        """Linha de alertas compactos + dois botoes de acao."""
        frame = QFrame()
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['bg_secondary']};
                border: 1px solid {COLORS['border']};
                border-radius: 10px;
            }}
        """)
        lay = QHBoxLayout(frame)
        lay.setContentsMargins(16, 12, 16, 12)
        lay.setSpacing(10)

        # Label "Alertas"
        bell = QLabel("\U0001F514  Alertas")
        bell.setStyleSheet(
            f"font-size: 13px; font-weight: bold; "
            f"color: {COLORS['text_secondary']}; background: transparent;"
        )
        lay.addWidget(bell)

        # Gerar alertas dinamicamente
        alerts = self._generate_alerts(config, data)
        for alert in alerts[:3]:
            lay.addWidget(self._make_compact_alert(alert), 1)

        lay.addStretch()

        # Botao "Ver todas as variaveis"
        btn_vars = QPushButton("\U0001F4CA  Ver todas as variáveis")
        btn_vars.setMinimumHeight(42)
        btn_vars.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        btn_vars.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLORS['accent']};
                color: #000000;
                font-size: 13px; font-weight: bold;
                border: none; border-radius: 8px;
                padding: 0 20px;
            }}
            QPushButton:hover {{
                background-color: #FFB300;
            }}
        """)
        btn_vars.clicked.connect(self._on_ver_variaveis)
        lay.addWidget(btn_vars)

        # Botao "Impacto financeiro"
        btn_fin = QPushButton("\u0024  Impacto financeiro  \u203A")
        btn_fin.setMinimumHeight(42)
        btn_fin.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        btn_fin.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLORS['bg_primary']};
                color: {COLORS['text_primary']};
                font-size: 13px; font-weight: bold;
                border: 1.5px solid {COLORS['border']};
                border-radius: 8px;
                padding: 0 20px;
            }}
            QPushButton:hover {{
                border-color: {COLORS['accent']};
                color: {COLORS['accent']};
            }}
        """)
        btn_fin.clicked.connect(self._on_impacto_financeiro)
        lay.addWidget(btn_fin)

        # Botao "Noticias"
        btn_news = QPushButton("\U0001F4F0  Notícias")
        btn_news.setMinimumHeight(42)
        btn_news.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        btn_news.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLORS['bg_primary']};
                color: {COLORS['text_secondary']};
                font-size: 13px; font-weight: bold;
                border: 1.5px solid {COLORS['border']};
                border-radius: 8px;
                padding: 0 16px;
            }}
            QPushButton:hover {{
                border-color: {COLORS['accent']};
                color: {COLORS['accent']};
            }}
        """)
        btn_news.clicked.connect(self._on_noticias)
        lay.addWidget(btn_news)

        # Botao "Rede de Risco"
        btn_net = QPushButton("🕸️  Rede de Risco")
        btn_net.setMinimumHeight(42)
        btn_net.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        btn_net.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLORS['bg_primary']};
                color: {COLORS['text_secondary']};
                font-size: 13px; font-weight: bold;
                border: 1.5px solid {COLORS['border']};
                border-radius: 8px;
                padding: 0 16px;
            }}
            QPushButton:hover {{
                border-color: #4FC3F7;
                color: #4FC3F7;
            }}
        """)
        btn_net.clicked.connect(self._on_rede_risco)
        lay.addWidget(btn_net)

        return frame

    def _on_noticias(self):
        self.news_requested.emit(
            self._current_subsector or "",
            self._current_keywords,
        )

    def _on_rede_risco(self):
        from src.ui.risk_network_modal import RiskNetworkModal
        modal = RiskNetworkModal(
            parent=self.window(),
            subsector_id=self._current_subsector,
        )
        modal.exec()

    def _make_compact_alert(self, alert: dict) -> QFrame:
        """Card horizontal compacto de alerta."""
        severity = alert.get("severity", "medium")
        colors = {
            "high": ("#EF5350", "#EF535018"),
            "medium": ("#FFA726", "#FFA72618"),
            "low": ("#42A5F5", "#42A5F518"),
        }
        badge_labels = {"high": "Alto", "medium": "Médio", "low": "Informativo"}
        color, bg = colors.get(severity, colors["medium"])

        frame = QFrame()
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: {bg};
                border: 1px solid {color}44;
                border-left: 3px solid {color};
                border-radius: 8px;
            }}
        """)

        lay = QHBoxLayout(frame)
        lay.setContentsMargins(10, 8, 10, 8)
        lay.setSpacing(8)

        icon_lbl = QLabel("\u26A0" if severity != "low" else "\u2139\uFE0F")
        icon_lbl.setStyleSheet(f"color: {color}; font-size: 16px; background: transparent;")
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignTop)
        lay.addWidget(icon_lbl)

        text_col = QVBoxLayout()
        text_col.setSpacing(2)
        t = QLabel(alert["title"])
        t.setStyleSheet(
            f"font-size: 12px; font-weight: bold; color: {color}; background: transparent;"
        )
        t.setWordWrap(True)
        text_col.addWidget(t)
        d = QLabel(alert.get("desc", ""))
        d.setStyleSheet(
            f"font-size: 11px; color: {COLORS['text_muted']}; background: transparent;"
        )
        d.setWordWrap(True)
        text_col.addWidget(d)
        lay.addLayout(text_col, 1)

        badge = QLabel(badge_labels.get(severity, "Médio"))
        badge.setStyleSheet(f"""
            color: {color};
            background-color: {color}28;
            border: 1px solid {color}66;
            border-radius: 6px;
            font-size: 10px; font-weight: bold;
            padding: 2px 8px;
        """)
        badge.setAlignment(Qt.AlignmentFlag.AlignTop)
        lay.addWidget(badge)
        return frame

    # ── Geracao de alertas dinamicos ──────────────────────────────

    def _generate_alerts(self, config: dict, data: dict) -> list[dict]:
        """Gera alertas baseados em dados reais e regras do config."""
        alerts = []
        weather = data.get("weather")
        subsector_id = self._current_subsector

        # Alerta para EAR (hidro)
        if subsector_id == "hidreletrica" and "ear" in data:
            ear = data["ear"]["ear_pct"].iloc[-1]
            if ear < 40:
                alerts.append({
                    "title": "Reservatórios em nível crítico",
                    "desc": f"EAR Sudeste em {ear:.0f}% — risco de racionamento.",
                    "severity": "high",
                })
            elif ear < 55:
                alerts.append({
                    "title": "Reservatórios abaixo da média",
                    "desc": f"EAR Sudeste em {ear:.0f}% — abaixo da média sazonal.",
                    "severity": "medium",
                })
            else:
                alerts.append({
                    "title": "Nível dos reservatórios adequado",
                    "desc": f"EAR Sudeste em {ear:.0f}% — dentro da normalidade.",
                    "severity": "low",
                })

        # Alerta de precipitacao
        if weather is not None and "precipitation_sum" in weather.columns:
            prec = weather["precipitation_sum"]
            mean = prec.mean()
            last30 = prec.tail(30).mean()
            pct = (last30 - mean) / mean * 100 if mean else 0
            if pct < -25:
                alerts.append({
                    "title": "Precipitação com anomalia negativa severa",
                    "desc": f"Acumulado 30 dias {pct:.0f}% abaixo da média histórica.",
                    "severity": "high",
                })
            elif pct < -10:
                alerts.append({
                    "title": "Precipitação abaixo da média histórica",
                    "desc": f"Acumulado 30 dias {pct:.0f}% vs média.",
                    "severity": "medium",
                })

        # Alerta de temperatura
        if weather is not None and "temperature_2m_mean" in weather.columns:
            temp = weather["temperature_2m_mean"].tail(7).mean()
            mean_t = weather["temperature_2m_mean"].mean()
            if temp > mean_t + 3:
                alerts.append({
                    "title": "Temperaturas acima da média",
                    "desc": f"Média 7d: {temp:.1f}°C (+{temp - mean_t:.1f}°C vs histórico).",
                    "severity": "medium",
                })

        # ENA (hidro)
        if subsector_id == "hidreletrica" and "ena" in data:
            ena = data["ena"]
            if "ena_pct_mlt" in ena.columns:
                last_ena = ena["ena_pct_mlt"].tail(30).mean()
                if last_ena < 70:
                    alerts.append({
                        "title": "Afluência abaixo da média histórica",
                        "desc": f"ENA a {last_ena:.0f}% da MLT nos últimos 30 dias.",
                        "severity": "medium",
                    })

        # Fallback: pelo menos 1 alerta informativo
        if not alerts:
            alerts.append({
                "title": "Operação dentro dos parâmetros",
                "desc": "Sem anomalias climáticas relevantes identificadas.",
                "severity": "low",
            })

        return alerts[:3]

    # ── Handlers dos botoes ───────────────────────────────────────

    def _on_ver_variaveis(self):
        """Abre dialogo com todas as variaveis do segmento."""
        from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton
        from config.subsector_dashboard import get_dashboard_config

        dlg = QDialog(self)
        dlg.setWindowTitle("Variáveis do Segmento")
        dlg.setMinimumSize(500, 400)
        dlg.setStyleSheet(f"background-color: {COLORS['bg_primary']};")

        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.setSpacing(12)

        cfg = get_dashboard_config(self._current_subsector or "")
        if cfg:
            title = QLabel(f"Variáveis — {cfg.get('title', '')}")
            title.setStyleSheet(
                f"font-size: 18px; font-weight: bold; "
                f"color: {COLORS['text_primary']}; background: transparent;"
            )
            lay.addWidget(title)

            all_cards = (
                cfg.get("operational_cards", []) +
                cfg.get("secondary_risk_cards", [])
            )
            for card in all_cards:
                lbl = QLabel(
                    f"• {card['label']}   —   "
                    f"{card.get('fallback_value', '')} {card.get('unit', '')}"
                )
                lbl.setStyleSheet(
                    f"color: {COLORS['text_secondary']}; font-size: 13px; background: transparent;"
                )
                lay.addWidget(lbl)

        lay.addStretch()
        close_btn = QPushButton("Fechar")
        close_btn.clicked.connect(dlg.accept)
        close_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLORS['accent']};
                color: #000; font-weight: bold;
                border: none; border-radius: 8px;
                padding: 8px 24px; font-size: 13px;
            }}
        """)
        lay.addWidget(close_btn, 0, Qt.AlignmentFlag.AlignRight)
        dlg.exec()

    def _on_impacto_financeiro(self):
        """Placeholder para tela de impacto financeiro."""
        from PySide6.QtWidgets import QMessageBox
        msg = QMessageBox(self)
        msg.setWindowTitle("Impacto Financeiro")
        msg.setText(
            "Módulo de Impacto Financeiro em desenvolvimento.\n\n"
            "Esta tela irá traduzir os riscos climáticos em:\n"
            "• Impacto na receita e margem operacional\n"
            "• Variação no spread de crédito\n"
            "• Exposição do portfólio a riscos físicos\n"
            "• Projeção de inadimplência sob cenários de stress"
        )
        msg.setStyleSheet(f"background-color: {COLORS['bg_secondary']}; color: {COLORS['text_primary']};")
        msg.exec()


# ══════════════════════════════════════════════════════════════════
#  HELPERS
# ══════════════════════════════════════════════════════════════════

def _card_frame() -> QFrame:
    """Retorna um QFrame com estilo de card padrao."""
    frame = QFrame()
    frame.setStyleSheet(f"""
        QFrame {{
            background-color: {COLORS['bg_secondary']};
            border: 1px solid {COLORS['border']};
            border-radius: 10px;
        }}
    """)
    return frame
