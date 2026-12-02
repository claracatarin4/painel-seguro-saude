"""
Painel interativo: custos de seguro saúde (dataset "Medical Cost Personal" do Kaggle)
https://www.kaggle.com/datasets/mirichoi0218/insurance

Como rodar:
    pip install -r requirements.txt
    streamlit run app.py

O visual (cores e fontes) fica em .streamlit/config.toml.
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

st.set_page_config(page_title="Custos de seguro saúde", layout="wide")

# Procura o CSV na pasta "dados/" ou, se não estiver lá, ao lado do app.py
PASTA = Path(__file__).parent
CAMINHO_CSV = next(
    (c for c in [PASTA / "dados" / "insurance.csv", PASTA / "insurance.csv"] if c.exists()),
    PASTA / "insurance.csv",
)

# ---------------------------------------------------------------------------
# Paleta: só duas cores com significado (fumante x não fumante) + tons neutros
# ---------------------------------------------------------------------------
TINTA = "#1E1E1C"
CINZA = "#8C8780"
GRADE = "#E6E0D6"
DESTAQUE = "#B4532A"  # fumantes
CORES_FUMANTE = {"Sim": DESTAQUE, "Não": CINZA}
FONTE = "IBM Plex Sans, Helvetica, Arial, sans-serif"

# Modelo de gráfico próprio, aplicado a todos os gráficos do Plotly
pio.templates["jornal"] = go.layout.Template(layout=dict(
    font=dict(family=FONTE, size=13, color=TINTA),
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    colorway=[CINZA, DESTAQUE],
    xaxis=dict(showgrid=False, linecolor=TINTA, ticks="outside", tickcolor=TINTA,
               title=dict(font=dict(size=12, color=CINZA))),
    yaxis=dict(gridcolor=GRADE, zeroline=False, showline=False,
               title=dict(font=dict(size=12, color=CINZA))),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0,
                title=None, font=dict(size=12)),
    margin=dict(l=0, r=10, t=30, b=0),
    hoverlabel=dict(bgcolor="white", font=dict(family=FONTE, color=TINTA)),
))
pio.templates.default = "jornal"

# Ajustes finos de CSS: números alinhados, títulos mais discretos, rodapé limpo
st.markdown(f"""
<style>
  .block-container {{ padding-top: 2.5rem; max-width: 1200px; }}
  h1 {{ font-weight: 600 !important; letter-spacing: -0.01em; }}
  h3 {{ font-weight: 500 !important; font-size: 1.25rem !important; margin-bottom: 0 !important; }}
  .sobretitulo {{ font-size: .75rem; letter-spacing: .12em; text-transform: uppercase;
                  color: {CINZA}; margin-bottom: .25rem; }}
  .linha-fina {{ color: #55524C; font-size: 1.05rem; max-width: 720px; margin-top: -.5rem; }}
  .kpis {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 0;
           border-top: 2px solid {TINTA}; border-bottom: 1px solid {GRADE}; margin: 1.5rem 0 2rem; }}
  .kpi {{ padding: .9rem 1rem .9rem 0; }}
  .kpi + .kpi {{ padding-left: 1rem; border-left: 1px solid {GRADE}; }}
  .kpi .rotulo {{ font-size: .75rem; letter-spacing: .08em; text-transform: uppercase; color: {CINZA}; }}
  .kpi .valor {{ font-size: 1.9rem; font-weight: 500; font-variant-numeric: tabular-nums; line-height: 1.3; }}
  .kpi .nota {{ font-size: .8rem; color: {CINZA}; }}
  .kpi .nota.alta {{ color: {DESTAQUE}; }}
  .legenda {{ font-size: .82rem; color: {CINZA}; margin-top: -.5rem; }}
  .fonte {{ font-size: .78rem; color: {CINZA}; border-top: 1px solid {GRADE};
            padding-top: .75rem; margin-top: 2rem; }}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# 1. Carregar e preparar os dados (lidos uma vez só, graças ao cache)
# ---------------------------------------------------------------------------
@st.cache_data
def carregar_dados() -> pd.DataFrame:
    df = pd.read_csv(CAMINHO_CSV)
    df = df.rename(columns={
        "age": "idade", "sex": "sexo", "bmi": "imc", "children": "filhos",
        "smoker": "fumante", "region": "regiao", "charges": "custo",
    })
    df["sexo"] = df["sexo"].map({"male": "Masculino", "female": "Feminino"})
    df["fumante"] = df["fumante"].map({"yes": "Sim", "no": "Não"})
    df["regiao"] = df["regiao"].map({
        "northeast": "Nordeste", "northwest": "Noroeste",
        "southeast": "Sudeste", "southwest": "Sudoeste",
    })
    df["faixa_imc"] = pd.cut(
        df["imc"], bins=[0, 18.5, 25, 30, 100],
        labels=["Abaixo do peso", "Normal", "Sobrepeso", "Obesidade"], right=False,
    )
    df["faixa_etaria"] = pd.cut(
        df["idade"], bins=[17, 29, 39, 49, 59, 64],
        labels=["18–29", "30–39", "40–49", "50–59", "60–64"],
    )
    return df


def dolar(valor: float) -> str:
    """Formata como US$ no padrão brasileiro (ex.: US$ 13.270)."""
    return "US$ " + f"{valor:,.0f}".replace(",", ".")


def numero_br(valor: float, casas: int = 1) -> str:
    return f"{valor:.{casas}f}".replace(".", ",")


def grafico(fig, altura=340):
    fig.update_layout(height=altura, legend_title_text="", separators=",.")
    fig.update_xaxes(showticklabels=True, automargin=True, tickfont=dict(size=11, color="#55524C"))
    fig.update_yaxes(showticklabels=True, automargin=True, title_standoff=12, tickfont=dict(size=11, color="#55524C"))
    # theme=None: usa o nosso modelo "jornal" em vez do tema padrão do Streamlit
    st.plotly_chart(fig, theme=None, width="stretch", config={"displayModeBar": False})


df = carregar_dados()

# ---------------------------------------------------------------------------
# 2. Filtros
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### Filtros")

    idade_min, idade_max = st.slider(
        "Idade", int(df["idade"].min()), int(df["idade"].max()),
        (int(df["idade"].min()), int(df["idade"].max())),
    )
    imc_min, imc_max = st.slider(
        "IMC", float(df["imc"].min()), float(df["imc"].max()),
        (float(df["imc"].min()), float(df["imc"].max())), step=0.5,
    )
    fumante = st.pills("Fumante", ["Sim", "Não"], selection_mode="multi", default=["Sim", "Não"])
    sexo = st.pills("Sexo", ["Feminino", "Masculino"], selection_mode="multi",
                    default=["Feminino", "Masculino"])
    regioes = st.pills("Região", sorted(df["regiao"].unique()), selection_mode="multi",
                       default=sorted(df["regiao"].unique()))
    opcoes_filhos = sorted(df["filhos"].unique())
    filhos = st.pills("Número de filhos", opcoes_filhos, selection_mode="multi",
                      default=opcoes_filhos)

filtrado = df[
    df["idade"].between(idade_min, idade_max)
    & df["imc"].between(imc_min, imc_max)
    & df["fumante"].isin(fumante)
    & df["sexo"].isin(sexo)
    & df["regiao"].isin(regioes)
    & df["filhos"].isin(filhos)
]
st.sidebar.caption(f"{len(filtrado)} de {len(df)} segurados")

# ---------------------------------------------------------------------------
# 3. Cabeçalho: a manchete muda conforme os filtros
# ---------------------------------------------------------------------------
st.markdown('<div class="sobretitulo">Seguro saúde · EUA</div>', unsafe_allow_html=True)

if filtrado.empty:
    st.title("Nenhum segurado com esses filtros")
    st.markdown('<p class="linha-fina">Afrouxe algum filtro na barra lateral.</p>',
                unsafe_allow_html=True)
    st.stop()

medias_fumo = filtrado.groupby("fumante")["custo"].mean()
if {"Sim", "Não"} <= set(medias_fumo.index):
    razao = medias_fumo["Sim"] / medias_fumo["Não"]
    st.title(f"Fumantes pagam {numero_br(razao)} vezes mais pelo seguro")
    linha_fina = (f"Entre os segurados selecionados, o custo anual médio de quem fuma é "
                  f"{dolar(medias_fumo['Sim'])}, contra {dolar(medias_fumo['Não'])} de quem não fuma. "
                  f"Idade e obesidade também pesam, mas bem menos.")
else:
    st.title("Quanto custa o seguro saúde de cada perfil")
    linha_fina = "Use os filtros na barra lateral para comparar grupos de segurados."
st.markdown(f'<p class="linha-fina">{linha_fina}</p>', unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# 4. Indicadores
# ---------------------------------------------------------------------------
media_geral = df["custo"].mean()
media_filtro = filtrado["custo"].mean()
variacao = (media_filtro / media_geral - 1) * 100
if len(filtrado) < len(df):
    nota_media = f'<div class="nota {"alta" if variacao > 0 else ""}">{variacao:+.0f}% em relação à média geral</div>'
else:
    nota_media = '<div class="nota">todos os segurados</div>'

st.markdown(f"""
<div class="kpis">
  <div class="kpi"><div class="rotulo">Segurados</div>
       <div class="valor">{len(filtrado):,}</div>
       <div class="nota">de {len(df):,} no total</div></div>
  <div class="kpi"><div class="rotulo">Custo médio anual</div>
       <div class="valor">{dolar(media_filtro)}</div>{nota_media}</div>
  <div class="kpi"><div class="rotulo">Custo mediano</div>
       <div class="valor">{dolar(filtrado['custo'].median())}</div>
       <div class="nota">metade paga menos que isso</div></div>
  <div class="kpi"><div class="rotulo">Fumantes</div>
       <div class="valor">{numero_br((filtrado['fumante'] == 'Sim').mean() * 100, 0)}%</div>
       <div class="nota">do grupo selecionado</div></div>
</div>
""".replace(",", "."), unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# 5. Gráficos
# ---------------------------------------------------------------------------
col1, col2 = st.columns(2, gap="large")

with col1:
    st.markdown("### O custo sobe com a idade, em três patamares")
    fig = px.scatter(
        filtrado, x="idade", y="custo", color="fumante",
        color_discrete_map=CORES_FUMANTE, opacity=0.65,
        hover_data={"imc": ":.1f", "regiao": True, "filhos": True},
        labels={"idade": "Idade", "custo": "Custo anual (US$)", "fumante": "Fumante"},
    )
    fig.update_traces(marker=dict(size=6, line=dict(width=0)))
    grafico(fig)
    st.markdown('<p class="legenda">Cada ponto é um segurado. A faixa de cima é quase toda de fumantes.</p>',
                unsafe_allow_html=True)

with col2:
    st.markdown("### A maioria paga menos de US$ 15 mil")
    fig = px.histogram(
        filtrado, x="custo", color="fumante", nbins=40, barmode="overlay",
        color_discrete_map=CORES_FUMANTE, opacity=0.8,
        labels={"custo": "Custo anual (US$)", "fumante": "Fumante"},
    )
    fig.update_layout(yaxis_title="Segurados", bargap=0.05)
    grafico(fig)
    st.markdown('<p class="legenda">Distribuição do custo anual, separada por fumantes e não fumantes.</p>',
                unsafe_allow_html=True)

col3, col4 = st.columns(2, gap="large")

with col3:
    st.markdown("### Obesidade agrava o custo de quem fuma")
    por_imc = (filtrado.groupby(["faixa_imc", "fumante"], observed=True)["custo"]
               .mean().reset_index())
    fig = px.bar(
        por_imc, x="faixa_imc", y="custo", color="fumante", barmode="group",
        color_discrete_map=CORES_FUMANTE,
        labels={"faixa_imc": "Faixa de IMC (OMS)", "custo": "Custo médio (US$)",
                "fumante": "Fumante"},
    )
    fig.update_layout(bargap=0.35, bargroupgap=0.05)
    grafico(fig)

with col4:
    st.markdown("### Custo médio por faixa etária")
    por_idade = (filtrado.groupby(["faixa_etaria", "fumante"], observed=True)["custo"]
                 .mean().reset_index())
    fig = px.line(
        por_idade, x="faixa_etaria", y="custo", color="fumante", markers=True,
        color_discrete_map=CORES_FUMANTE,
        labels={"faixa_etaria": "Faixa etária", "custo": "Custo médio (US$)",
                "fumante": "Fumante"},
    )
    fig.update_traces(line=dict(width=2.5), marker=dict(size=7))
    grafico(fig)

st.markdown("### A região faz pouca diferença")
fig = px.box(
    filtrado, x="custo", y="regiao", points="outliers",
    labels={"regiao": "", "custo": "Custo anual (US$)"},
)
fig.update_traces(marker=dict(color=CINZA, size=4), line=dict(color=TINTA, width=1.2),
                  fillcolor="rgba(140,135,128,0.15)")
fig.update_layout(xaxis=dict(showgrid=True, gridcolor=GRADE), yaxis=dict(showgrid=False))
grafico(fig, altura=280)
st.markdown('<p class="legenda">A caixa mostra onde estão 50% dos segurados de cada região; '
            'o traço do meio é a mediana.</p>', unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# 6. Dados e fonte
# ---------------------------------------------------------------------------
with st.expander("Ver dados filtrados"):
    st.dataframe(filtrado, width="stretch", hide_index=True)
    st.download_button(
        "Baixar CSV", filtrado.to_csv(index=False).encode("utf-8"),
        file_name="seguro_filtrado.csv", mime="text/csv",
    )

st.markdown(
    '<div class="fonte">Fonte: <i>Medical Cost Personal Datasets</i>, Kaggle (1.338 segurados). '
    'Valores em dólares americanos, custo anual cobrado pelo seguro.</div>',
    unsafe_allow_html=True,
)
