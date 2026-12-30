"""
Geração dos gráficos executivos do Projeto 1 — Inteligência de Mercado no Setor Bancário.

Conecta-se às 3 views analíticas no PostgreSQL (Supabase) via SQLAlchemy e exporta
gráficos em alta resolução (PNG) na pasta images/:
  1. images/01_saldo_agencias_5a.png
  2. images/02_oceano_azul_bancario.png
  3. images/03_substituicao_bancaria.png
"""

from pathlib import Path
import math
import os

from dotenv import load_dotenv
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from sqlalchemy import create_engine


# Caminhos do projeto
ROOT_DIR = Path(__file__).resolve().parent.parent
IMAGES_DIR = ROOT_DIR / "images"
IMAGES_DIR.mkdir(parents=True, exist_ok=True)

# Paleta corporativa (mercado financeiro / consultoria)
COR_NAVY = "#0F172A"
COR_SLATE = "#475569"
COR_GRID = "#E2E8F0"
COR_FUNDO = "#FFFFFF"
COR_TEAL = "#0D9488"      # Aberturas / Cooperativas / Positivo
COR_BLUE = "#2563EB"      # Correspondentes / Destaque primário
COR_RED = "#DC2626"       # Fechamentos / Déficit
COR_DARK_RED = "#991B1B"  # Saldo negativo severo
COR_AMBER = "#D97706"     # Alerta / Norte
COR_PURPLE = "#7C3AED"    # Sul

FONT_FAMILY = "Inter, DejaVu Sans, Arial, sans-serif"

UF_PARA_REGIAO = {
    "AC": "Norte", "AP": "Norte", "AM": "Norte", "PA": "Norte",
    "RO": "Norte", "RR": "Norte", "TO": "Norte",
    "AL": "Nordeste", "BA": "Nordeste", "CE": "Nordeste", "MA": "Nordeste",
    "PB": "Nordeste", "PE": "Nordeste", "PI": "Nordeste", "RN": "Nordeste", "SE": "Nordeste",
    "DF": "Centro-Oeste", "GO": "Centro-Oeste", "MT": "Centro-Oeste", "MS": "Centro-Oeste",
    "ES": "Sudeste", "MG": "Sudeste", "RJ": "Sudeste", "SP": "Sudeste",
    "PR": "Sul", "RS": "Sul", "SC": "Sul",
}

CORES_REGIAO = {
    "Sudeste": COR_BLUE,
    "Nordeste": COR_TEAL,
    "Norte": COR_AMBER,
    "Sul": COR_PURPLE,
    "Centro-Oeste": COR_RED,
}


def fmt_int(valor: int | float) -> str:
    """Formata número inteiro no padrão brasileiro (separador de milhar com ponto)."""
    return f"{int(round(valor)):,}".replace(",", ".")


def fmt_dec(valor: float, casas: int = 2) -> str:
    """Formata número decimal no padrão brasileiro (vírgula decimal)."""
    return f"{valor:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def conectar_banco():
    """Carrega DATABASE_URL do arquivo .env e cria a engine SQLAlchemy."""
    load_dotenv(ROOT_DIR / ".env")
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError(
            "Variável DATABASE_URL não encontrada. Configure o arquivo .env na raiz do projeto."
        )
    if database_url.startswith("postgresql://"):
        database_url = database_url.replace("postgresql://", "postgresql+psycopg2://", 1)
    return create_engine(database_url)


def gerar_grafico_01_saldo_agencias(df: pd.DataFrame) -> Path:
    """
    Gráfico 1: Dinâmica de Abertura vs. Fechamento e Saldo Líquido de Agências
    Tradicionais por Porte de Município (Últimos 5 Anos).
    """
    # Ordenar do menor para o maior porte (de baixo para cima no gráfico horizontal: Metrópole no topo)
    df = df.sort_values("porte_municipio", ascending=True).copy()

    labels_limpos = {
        "1. Pequeno (< 20 mil)": "Pequeno<br>(< 20 mil hab.)",
        "2. Médio (20 mil a 100 mil)": "Médio<br>(20 mil a 100 mil)",
        "3. Grande (100 mil a 500 mil)": "Grande<br>(100 mil a 500 mil)",
        "4. Metrópole (> 500 mil)": "Metrópole<br>(> 500 mil hab.)",
    }
    df["porte_label"] = df["porte_municipio"].map(labels_limpos).fillna(df["porte_municipio"])
    df["razao_fech_abert"] = df["fechamentos_5a"] / df["aberturas_5a"].replace(0, pd.NA)

    total_aberturas = int(df["aberturas_5a"].sum())
    total_fechamentos = int(df["fechamentos_5a"].sum())
    total_saldo = int(df["saldo_liquido_5a"].sum())

    fig = make_subplots(
        rows=1,
        cols=2,
        shared_yaxes=True,
        column_widths=[0.57, 0.43],
        horizontal_spacing=0.06,
        subplot_titles=(
            "<b>Aberturas vs. Fechamentos de Agências</b>",
            "<b>Saldo Líquido (Aberturas − Fechamentos)</b>",
        ),
    )

    # Painel Esquerdo: Fechamentos e Aberturas
    fig.add_trace(
        go.Bar(
            y=df["porte_label"],
            x=df["fechamentos_5a"],
            name="Fechamentos (Baixadas)",
            orientation="h",
            marker_color=COR_RED,
            marker_line_width=0,
            text=[f"  {fmt_int(v)}" for v in df["fechamentos_5a"]],
            textposition="outside",
            textfont=dict(size=12, color=COR_RED, family=FONT_FAMILY),
            cliponaxis=False,
        ),
        row=1,
        col=1,
    )

    fig.add_trace(
        go.Bar(
            y=df["porte_label"],
            x=df["aberturas_5a"],
            name="Aberturas (Novas)",
            orientation="h",
            marker_color=COR_TEAL,
            marker_line_width=0,
            text=[f"  {fmt_int(v)}" for v in df["aberturas_5a"]],
            textposition="outside",
            textfont=dict(size=12, color=COR_TEAL, family=FONT_FAMILY),
            cliponaxis=False,
        ),
        row=1,
        col=1,
    )

    # Painel Direito: Saldo Líquido (valores negativos indo para a esquerda)
    cores_saldo = [
        COR_DARK_RED if v <= -400 else "#E11D48" for v in df["saldo_liquido_5a"]
    ]
    textos_saldo = [f"{fmt_int(s)}  " for s in df["saldo_liquido_5a"]]

    fig.add_trace(
        go.Bar(
            y=df["porte_label"],
            x=df["saldo_liquido_5a"],
            name="Saldo Líquido (5 anos)",
            orientation="h",
            marker_color=cores_saldo,
            marker_line_width=0,
            width=0.52,
            text=textos_saldo,
            textposition="outside",
            textfont=dict(size=12.5, color=COR_NAVY, family=FONT_FAMILY),
            cliponaxis=False,
            showlegend=False,
        ),
        row=1,
        col=2,
    )

    fig.add_vline(x=0, line_width=1.5, line_color=COR_NAVY, row=1, col=2)

    # Anotação executiva destacando a desertificação em cidades pequenas
    fig.add_annotation(
        x=-340,
        y=0.22,
        text="<b>47,5 fechamentos</b><br>para cada abertura",
        showarrow=True,
        arrowhead=2,
        arrowcolor=COR_DARK_RED,
        ax=-210,
        ay=-65,
        bgcolor="#FEF2F2",
        bordercolor="#FECACA",
        borderwidth=1,
        borderpad=6,
        font=dict(size=11.5, color=COR_DARK_RED, family=FONT_FAMILY),
        xref="x2",
        yref="y2",
    )

    fig.update_layout(
        title=dict(
            text=(
                "<b>Encolhimento da Rede Bancária Tradicional por Porte de Município (Últimos 5 Anos)</b>"
                f"<br><span style='font-size:14px; color:{COR_SLATE}; font-weight:normal'>"
                f"Brasil: <b>{fmt_int(total_aberturas)} aberturas</b> vs. "
                f"<b>{fmt_int(total_fechamentos)} fechamentos</b> | "
                f"Saldo líquido de <b style='color:{COR_RED}'>{fmt_int(total_saldo)} agências</b> "
                "(CNAEs 6421-2/00 e 6422-1/00)</span>"
            ),
            x=0.03,
            y=0.95,
            xanchor="left",
            font=dict(size=20, color=COR_NAVY, family=FONT_FAMILY),
        ),
        barmode="group",
        bargap=0.28,
        bargroupgap=0.08,
        paper_bgcolor=COR_FUNDO,
        plot_bgcolor=COR_FUNDO,
        font=dict(family=FONT_FAMILY, color=COR_NAVY),
        width=1360,
        height=720,
        margin=dict(l=165, r=55, t=155, b=95),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.09,
            xanchor="left",
            x=0.0,
            font=dict(size=12, color=COR_NAVY),
        ),
    )

    # Ajustes dos eixos
    fig.update_xaxes(
        title_text="Quantidade de Agências",
        range=[0, 1320],
        showgrid=True,
        gridcolor=COR_GRID,
        zeroline=True,
        zerolinecolor=COR_NAVY,
        tickfont=dict(size=11, color=COR_SLATE),
        title_font=dict(size=12, color=COR_SLATE),
        row=1,
        col=1,
    )
    fig.update_xaxes(
        title_text="Saldo Líquido de Agências",
        range=[-1080, 60],
        showgrid=True,
        gridcolor=COR_GRID,
        zeroline=False,
        tickfont=dict(size=11, color=COR_SLATE),
        title_font=dict(size=12, color=COR_SLATE),
        row=1,
        col=2,
    )
    fig.update_yaxes(
        tickfont=dict(size=12, color=COR_NAVY),
        showgrid=False,
        row=1,
        col=1,
    )

    # Estilizar subtítulos dos painéis
    for annotation in fig.layout.annotations[:2]:
        annotation.font.size = 14
        annotation.font.color = COR_NAVY
        annotation.y = 1.03

    # Rodapé com fonte
    fig.add_annotation(
        text="Fonte: Receita Federal (CNPJ) e IBGE | View: public.vw_saldo_agencias_5a (PostgreSQL / Supabase)",
        xref="paper",
        yref="paper",
        x=0.0,
        y=-0.15,
        showarrow=False,
        font=dict(size=11, color=COR_SLATE, family=FONT_FAMILY),
    )

    output_path = IMAGES_DIR / "01_saldo_agencias_5a.png"
    fig.write_image(str(output_path), scale=2)
    return output_path


def gerar_grafico_02_oceano_azul(df: pd.DataFrame) -> Path:
    """
    Gráfico 2: Mapa de Oportunidades — Top 20 Municípios 'Oceano Azul' Bancário.
    PIB per Capita (escala log) vs. Densidade Bancária, com tamanho proporcional
    ao saldo de empregos formais (CAGED) e cor por macrorregião.
    """
    df = df.copy()
    df["regiao"] = df["sigla_uf"].map(UF_PARA_REGIAO).fillna("Outra")
    df["cidade_uf"] = df["nome_municipio"] + " (" + df["sigla_uf"] + ")"
    df["pib_mil"] = df["pib_per_capita"].astype(float) / 1000.0

    # Escala de tamanho das bolhas (raiz quadrada para área proporcional ao saldo CAGED)
    max_emp = df["saldo_empregos_12m"].max()
    df["marker_size"] = 14 + 42 * (df["saldo_empregos_12m"] / max_emp) ** 0.55

    fig = go.Figure()

    # Faixa de fundo destacando a zona de altíssima oportunidade (menor densidade bancária)
    fig.add_hrect(
        y0=0.18,
        y1=0.55,
        fillcolor="#ECFDF5",
        opacity=0.65,
        line_width=0,
        layer="below",
    )
    fig.add_annotation(
        x=math.log10(175),
        y=0.535,
        text="<b>ZONA DE MAIOR LACUNA BANCÁRIA</b><br>Menos de 0,55 unidade por 10 mil hab.",
        showarrow=False,
        xanchor="left",
        yanchor="top",
        align="left",
        font=dict(size=11, color="#065F46", family=FONT_FAMILY),
        bgcolor="rgba(236, 253, 245, 0.92)",
        bordercolor="#A7F3D0",
        borderwidth=1,
        borderpad=6,
    )

    # Linha tracejada separando os polos de royalties (> R$ 500k) dos polos industriais/serviços
    fig.add_vline(
        x=320,
        line_dash="dot",
        line_width=1.3,
        line_color="#94A3B8",
    )
    fig.add_annotation(
        x=math.log10(335),
        y=0.815,
        text="<b>Polos de Petróleo / Royalties</b><br>(PIB per capita > R$ 600 mil)",
        showarrow=False,
        xanchor="left",
        yanchor="top",
        align="left",
        font=dict(size=11, color=COR_SLATE, family=FONT_FAMILY),
    )

    # Plotar por macrorregião para legenda limpa
    ordem_regioes = ["Sudeste", "Nordeste", "Norte", "Sul", "Centro-Oeste"]
    for regiao in ordem_regioes:
        sub = df[df["regiao"] == regiao]
        if sub.empty:
            continue
        fig.add_trace(
            go.Scatter(
                x=sub["pib_mil"],
                y=sub["unidades_por_10k_hab"],
                mode="markers",
                name=f"{regiao} ({len(sub)})",
                marker=dict(
                    size=sub["marker_size"],
                    color=CORES_REGIAO.get(regiao, COR_SLATE),
                    opacity=0.84,
                    line=dict(width=1.6, color="#FFFFFF"),
                ),
            )
        )

    # Posicionamento manual calibrado (em eixo X log10, x da anotação deve ser log10(pib_mil);
    # ay negativo = acima, ay positivo = abaixo)
    offsets_rotulos = {
        "Saquarema": (0, -34, "center"),
        "São Francisco do Conde": (-18, 22, "right"),
        "Maricá": (-22, -24, "right"),
        "Ipojuca": (18, -16, "left"),
        "São Gonçalo do Amarante": (16, 0, "left"),
        "Itapissuma": (12, -22, "left"),
        "Araruama": (20, -18, "left"),
        "Salto": (14, -44, "left"),
        "Mangaratiba": (-12, -76, "right"),
        "Pinhais": (-28, -32, "right"),
        "Angra dos Reis": (-28, -4, "right"),
        "Simões Filho": (-30, -8, "right"),
        "Conceição do Jacuípe": (-30, 4, "right"),
        "Cabo de Santo Agostinho": (-28, 34, "right"),
        "Embu das Artes": (14, 0, "left"),
        "Hortolândia": (24, 2, "left"),
        "Parauapebas": (58, -12, "left"),
        "Pojuca": (44, 16, "left"),
        "Camaçari": (60, 40, "left"),
        "Duque de Caxias": (40, 38, "left"),
    }

    destaques_negrito = {
        "Duque de Caxias",
        "Camaçari",
        "Cabo de Santo Agostinho",
        "Parauapebas",
        "Maricá",
        "Saquarema",
        "Embu das Artes",
        "São Gonçalo do Amarante",
    }

    for _, row in df.iterrows():
        nome = row["nome_municipio"]
        uf = row["sigla_uf"]
        emp = int(row["saldo_empregos_12m"])
        ax, ay, xanchor = offsets_rotulos.get(nome, (14, 0, "left"))

        if nome in destaques_negrito:
            label = f"<b>{nome} ({uf})</b><br><span style='font-size:10px; color:{COR_SLATE}'>+{fmt_int(emp)} emp.</span>"
        else:
            label = f"{nome} ({uf})"

        fig.add_annotation(
            x=math.log10(row["pib_mil"]),
            y=row["unidades_por_10k_hab"],
            text=label,
            showarrow=True,
            arrowhead=0,
            arrowwidth=1.0,
            arrowcolor="#94A3B8",
            ax=ax,
            ay=ay,
            xanchor=xanchor,
            align="left" if xanchor == "left" else ("right" if xanchor == "right" else "center"),
            font=dict(size=10.5, color=COR_NAVY, family=FONT_FAMILY),
        )

    # Caixa de legenda auxiliar explicando o tamanho das bolhas
    fig.add_annotation(
        xref="paper",
        yref="paper",
        x=0.99,
        y=0.02,
        xanchor="right",
        yanchor="bottom",
        showarrow=False,
        align="left",
        text=(
            "<b>Leitura do gráfico:</b><br>"
            "• <b>Tamanho da bolha</b> = Saldo de empregos formais (CAGED)<br>"
            "• <b>Mais à direita</b> = Maior PIB per capita (Top 25% do país)<br>"
            "• <b>Mais abaixo</b> = Menor concorrência bancária (Bottom 25%)"
        ),
        bgcolor="#F8FAFC",
        bordercolor=COR_GRID,
        borderwidth=1,
        borderpad=8,
        font=dict(size=11, color=COR_NAVY, family=FONT_FAMILY),
    )

    total_emp_top20 = int(df["saldo_empregos_12m"].sum())

    fig.update_layout(
        title=dict(
            text=(
                "<b>Mapa 'Oceano Azul' Bancário: Top 20 Municípios com Alta Renda e Baixa Oferta Bancária</b>"
                f"<br><span style='font-size:14px; color:{COR_SLATE}; font-weight:normal'>"
                "Critérios: População ≥ 20 mil | PIB per capita ≥ P75 | Densidade bancária ≤ P25 | "
                f"CAGED positivo (<b>+{fmt_int(total_emp_top20)} empregos</b> somados no Top 20)</span>"
            ),
            x=0.03,
            y=0.96,
            xanchor="left",
            font=dict(size=19, color=COR_NAVY, family=FONT_FAMILY),
        ),
        paper_bgcolor=COR_FUNDO,
        plot_bgcolor=COR_FUNDO,
        font=dict(family=FONT_FAMILY, color=COR_NAVY),
        width=1420,
        height=840,
        margin=dict(l=85, r=55, t=140, b=95),
        legend=dict(
            title=dict(text="<b>Macrorregião</b>", font=dict(size=12)),
            orientation="h",
            yanchor="bottom",
            y=1.01,
            xanchor="left",
            x=0.0,
            font=dict(size=12, color=COR_NAVY),
        ),
    )

    fig.update_xaxes(
        title_text="PIB per Capita (R$ mil — escala logarítmica)",
        type="log",
        range=[1.64, 2.95],  # ~44 mil até ~890 mil
        tickvals=[50, 70, 100, 150, 200, 300, 500, 700],
        ticktext=["R$ 50 mil", "R$ 70 mil", "R$ 100 mil", "R$ 150 mil", "R$ 200 mil", "R$ 300 mil", "R$ 500 mil", "R$ 700 mil"],
        showgrid=True,
        gridcolor=COR_GRID,
        tickfont=dict(size=11, color=COR_SLATE),
        title_font=dict(size=13, color=COR_NAVY),
    )

    fig.update_yaxes(
        title_text="Densidade Bancária Ativa (unidades por 10 mil habitantes)",
        range=[0.18, 0.85],
        dtick=0.1,
        tickformat=".2f",
        showgrid=True,
        gridcolor=COR_GRID,
        tickfont=dict(size=11, color=COR_SLATE),
        title_font=dict(size=13, color=COR_NAVY),
    )

    fig.add_annotation(
        text="Fonte: Receita Federal (CNPJ), IBGE e Novo CAGED | View: public.vw_oceano_azul_bancario (PostgreSQL / Supabase)",
        xref="paper",
        yref="paper",
        x=0.0,
        y=-0.10,
        showarrow=False,
        font=dict(size=11, color=COR_SLATE, family=FONT_FAMILY),
    )

    output_path = IMAGES_DIR / "02_oceano_azul_bancario.png"
    fig.write_image(str(output_path), scale=2)
    return output_path


def gerar_grafico_03_substituicao(df: pd.DataFrame) -> Path:
    """
    Gráfico 3: Efeito Substituição Bancária (Top 30 Municípios com Maior Fechamento de Agências).
    Painel Esquerdo: Taxa de Substituição (Novos Correspondentes + Cooperativas ÷ Agências Fechadas).
    Painel Direito: Composição dos Novos Pontos (% Correspondentes Bancários vs. % Cooperativas).
    """
    df = df.copy()
    df["total_novos"] = df["novos_correspondentes"] + df["novas_cooperativas"]
    df["pct_corr"] = (df["novos_correspondentes"] / df["total_novos"]) * 100.0
    df["pct_coop"] = (df["novas_cooperativas"] / df["total_novos"]) * 100.0
    df["cidade_uf"] = df["nome_municipio"] + " (" + df["sigla_uf"] + ")"

    # Ordenar pela taxa_substituicao (crescente para que a maior fique no topo do gráfico horizontal)
    df = df.sort_values(["taxa_substituicao", "total_novos"], ascending=[True, True]).reset_index(drop=True)

    total_fech = int(df["bancos_fechados"].sum())
    total_corr = int(df["novos_correspondentes"].sum())
    total_coop = int(df["novas_cooperativas"].sum())
    total_novos = total_corr + total_coop
    taxa_media_ponderada = total_novos / total_fech
    qtd_deficit = int((df["taxa_substituicao"] < 1.0).sum())

    fig = make_subplots(
        rows=1,
        cols=2,
        shared_yaxes=True,
        column_widths=[0.60, 0.40],
        horizontal_spacing=0.05,
        subplot_titles=(
            "<b>Taxa de Substituição (Novos Pontos ÷ Agências Fechadas)</b>",
            "<b>Mix das Novas Unidades (% Correspondentes vs. % Cooperativas)</b>",
        ),
    )

    # Cores das barras de taxa: vermelho para déficit (<1x), azul forte para destaques (>=4x), azul médio padrão
    cores_taxa = []
    for taxa in df["taxa_substituicao"]:
        if taxa < 1.0:
            cores_taxa.append(COR_RED)
        elif taxa >= 4.0:
            cores_taxa.append("#1D4ED8")
        else:
            cores_taxa.append("#60A5FA")

    textos_taxa = [
        f"  <b>{fmt_dec(t, 2)}x</b>  <span style='color:{COR_SLATE}'>({fmt_int(f)} fech. → {fmt_int(n)} novos)</span>"
        for t, f, n in zip(df["taxa_substituicao"], df["bancos_fechados"], df["total_novos"])
    ]

    fig.add_trace(
        go.Bar(
            y=df["cidade_uf"],
            x=df["taxa_substituicao"],
            orientation="h",
            marker_color=cores_taxa,
            marker_line_width=0,
            text=textos_taxa,
            textposition="outside",
            textfont=dict(size=10.5, color=COR_NAVY, family=FONT_FAMILY),
            cliponaxis=False,
            showlegend=False,
        ),
        row=1,
        col=1,
    )

    # Linha vertical de equilíbrio (1,0x)
    fig.add_vline(
        x=1.0,
        line_dash="dash",
        line_width=1.5,
        line_color=COR_RED,
        row=1,
        col=1,
    )
    fig.add_annotation(
        x=4.8,
        y=1.1,
        text=(
            "<b>Linha tracejada vermelha = Equilíbrio (1,0x)</b><br>"
            "Apenas <b>Belém (0,67x)</b> e <b>Diadema (0,64x)</b><br>"
            "ficaram em déficit líquido de pontos"
        ),
        showarrow=False,
        xanchor="left",
        align="left",
        font=dict(size=10.5, color=COR_DARK_RED, family=FONT_FAMILY),
        bgcolor="#FEF2F2",
        bordercolor="#FECACA",
        borderwidth=1,
        borderpad=7,
        xref="x1",
        yref="y1",
    )

    # Painel Direito: Mix 100% empilhado (% Correspondentes vs. % Cooperativas)
    fig.add_trace(
        go.Bar(
            y=df["cidade_uf"],
            x=df["pct_corr"],
            name=f"Correspondentes Bancários ({fmt_int(total_corr)} | {fmt_dec(total_corr / total_novos * 100, 1)}%)",
            orientation="h",
            marker_color=COR_BLUE,
            marker_line_width=0,
            text=[f"{v:.0f}%" if v >= 16 else "" for v in df["pct_corr"]],
            textposition="inside",
            insidetextanchor="middle",
            textfont=dict(size=10, color="#FFFFFF", family=FONT_FAMILY),
        ),
        row=1,
        col=2,
    )

    fig.add_trace(
        go.Bar(
            y=df["cidade_uf"],
            x=df["pct_coop"],
            name=f"Cooperativas de Crédito ({fmt_int(total_coop)} | {fmt_dec(total_coop / total_novos * 100, 1)}%)",
            orientation="h",
            marker_color=COR_TEAL,
            marker_line_width=0,
            text=[f"{v:.0f}%" if v >= 12 else "" for v in df["pct_coop"]],
            textposition="inside",
            insidetextanchor="middle",
            textfont=dict(size=10, color="#FFFFFF", family=FONT_FAMILY),
        ),
        row=1,
        col=2,
    )

    fig.update_layout(
        title=dict(
            text=(
                "<b>Efeito Substituição Bancária: Correspondentes e Cooperativas vs. Agências Fechadas (Top 30 Cidades)</b>"
                f"<br><span style='font-size:14px; color:{COR_SLATE}; font-weight:normal'>"
                f"Top 30 em fechamentos: <b>{fmt_int(total_fech)} agências fechadas</b> vs. "
                f"<b>{fmt_int(total_novos)} novos pontos</b> (taxa agregada de <b>{fmt_dec(taxa_media_ponderada, 2)}x</b>) | "
                f"Apenas <b style='color:{COR_RED}'>{qtd_deficit} cidades</b> ficaram abaixo de 1,0x</span>"
            ),
            x=0.02,
            y=0.97,
            xanchor="left",
            font=dict(size=18.5, color=COR_NAVY, family=FONT_FAMILY),
        ),
        barmode="stack",
        bargap=0.22,
        paper_bgcolor=COR_FUNDO,
        plot_bgcolor=COR_FUNDO,
        font=dict(family=FONT_FAMILY, color=COR_NAVY),
        width=1460,
        height=1060,
        margin=dict(l=185, r=45, t=145, b=105),
        legend=dict(
            orientation="h",
            traceorder="normal",
            yanchor="bottom",
            y=1.035,
            xanchor="right",
            x=1.0,
            font=dict(size=11.5, color=COR_NAVY),
        ),
    )

    fig.update_xaxes(
        title_text="Taxa de Substituição (x)",
        range=[0, 12.6],
        dtick=2,
        showgrid=True,
        gridcolor=COR_GRID,
        zeroline=True,
        zerolinecolor=COR_NAVY,
        tickfont=dict(size=11, color=COR_SLATE),
        title_font=dict(size=12, color=COR_NAVY),
        row=1,
        col=1,
    )
    fig.update_xaxes(
        title_text="Participação no Total de Novos Pontos (%)",
        range=[0, 100],
        dtick=25,
        ticksuffix="%",
        showgrid=False,
        tickfont=dict(size=11, color=COR_SLATE),
        title_font=dict(size=12, color=COR_NAVY),
        row=1,
        col=2,
    )
    fig.update_yaxes(
        tickfont=dict(size=11, color=COR_NAVY),
        showgrid=False,
        row=1,
        col=1,
    )

    for annotation in fig.layout.annotations[:2]:
        annotation.font.size = 13.5
        annotation.font.color = COR_NAVY
        annotation.y = 1.01

    fig.add_annotation(
        text="Fonte: Receita Federal (CNPJ) e IBGE | View: public.vw_substituicao_bancaria (PostgreSQL / Supabase)",
        xref="paper",
        yref="paper",
        x=0.0,
        y=-0.088,
        showarrow=False,
        font=dict(size=11, color=COR_SLATE, family=FONT_FAMILY),
    )

    output_path = IMAGES_DIR / "03_substituicao_bancaria.png"
    fig.write_image(str(output_path), scale=2)
    return output_path


def main() -> None:
    print("Conectando ao PostgreSQL (Supabase)...")
    engine = conectar_banco()

    with engine.connect() as conn:
        df_saldo = pd.read_sql("SELECT * FROM public.vw_saldo_agencias_5a", conn)
        df_oceano = pd.read_sql("SELECT * FROM public.vw_oceano_azul_bancario", conn)
        df_subst = pd.read_sql("SELECT * FROM public.vw_substituicao_bancaria", conn)

    print(
        f"Views carregadas: vw_saldo_agencias_5a ({len(df_saldo)} linhas), "
        f"vw_oceano_azul_bancario ({len(df_oceano)} linhas), "
        f"vw_substituicao_bancaria ({len(df_subst)} linhas)."
    )

    p1 = gerar_grafico_01_saldo_agencias(df_saldo)
    print(f"[OK] Gráfico 1 salvo em: {p1}")

    p2 = gerar_grafico_02_oceano_azul(df_oceano)
    print(f"[OK] Gráfico 2 salvo em: {p2}")

    p3 = gerar_grafico_03_substituicao(df_subst)
    print(f"[OK] Gráfico 3 salvo em: {p3}")


if __name__ == "__main__":
    main()
