import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ── Configuracao da pagina ──────────────────────────────────────────────────
st.set_page_config(
    page_title="Desemprego no Brasil 2015-2024",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
.main-title { font-size:2.2rem; font-weight:800; color:#1a3a5c; }
.sub-title  { font-size:1rem; color:#666; margin-bottom:1rem; }
.kpi-card   { background:#f0f4fa; border-radius:12px; padding:16px 18px;
               border-left:5px solid #1a6ab1; margin-bottom:6px; }
.kpi-label  { font-size:.75rem; color:#888; text-transform:uppercase; letter-spacing:.06em; }
.kpi-value  { font-size:1.8rem; font-weight:800; color:#1a3a5c; }
.kpi-sub    { font-size:.78rem; color:#aaa; }
.sec        { font-size:1.15rem; font-weight:700; color:#1a3a5c;
               border-bottom:2px solid #1a6ab1; padding-bottom:3px; margin:20px 0 10px; }
.box-green  { background:#eef7ee; border-left:4px solid #4caf50;
               padding:10px 14px; border-radius:8px; font-size:.9rem; }
.box-red    { background:#fce4ec; border-left:4px solid #e53935;
               padding:10px 14px; border-radius:8px; font-size:.9rem; }
.box-yellow { background:#fff8e1; border-left:4px solid #f9a825;
               padding:10px 14px; border-radius:8px; font-size:.9rem; }
</style>
""", unsafe_allow_html=True)

# ── Carregamento ────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("dados/simulacao_desemprego_brasil.csv")
    df["data"] = pd.to_datetime(df["data"])
    return df

df_full = load_data()

# ── Cabecalho ───────────────────────────────────────────────────────────────
st.markdown('<div class="main-title">📊 Evolução do Desemprego no Brasil</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Dashboard analítico · 2015–2024 · Base simulada PNAD/IBGE · 800 registros</div>', unsafe_allow_html=True)

# ── Sidebar / Filtros ───────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🔍 Filtros")

    anos = sorted(df_full["ano"].unique())
    ano_range = st.slider("Período (ano)",
                          min_value=int(min(anos)), max_value=int(max(anos)),
                          value=(int(min(anos)), int(max(anos))))

    trimestres = st.multiselect("Trimestre", [1, 2, 3, 4], default=[1, 2, 3, 4],
                                 format_func=lambda x: f"T{x}")

    regioes = st.multiselect("Região",
                              sorted(df_full["regiao"].unique()),
                              default=sorted(df_full["regiao"].unique()))

    ufs = st.multiselect("Estado (UF)",
                          sorted(df_full["uf"].unique()),
                          default=sorted(df_full["uf"].unique()))

    setores = st.multiselect("Setor econômico",
                              sorted(df_full["setor_predominante"].unique()),
                              default=sorted(df_full["setor_predominante"].unique()))

    riscos = st.multiselect("Nível de risco",
                             ["Baixo", "Médio", "Alto", "Crítico"],
                             default=["Baixo", "Médio", "Alto", "Crítico"])

    st.markdown("---")
    st.caption("Projeto G2 · Tema 4")

# ── Aplicar filtros ─────────────────────────────────────────────────────────
df = df_full[
    (df_full["ano"] >= ano_range[0]) &
    (df_full["ano"] <= ano_range[1]) &
    (df_full["trimestre"].isin(trimestres)) &
    (df_full["regiao"].isin(regioes)) &
    (df_full["uf"].isin(ufs)) &
    (df_full["setor_predominante"].isin(setores)) &
    (df_full["nivel_risco"].isin(riscos))
].copy()

if df.empty:
    st.warning("Nenhum dado encontrado com os filtros selecionados.")
    st.stop()

# ── KPIs ────────────────────────────────────────────────────────────────────
st.markdown('<div class="sec">🎯 Indicadores-Chave (KPIs)</div>', unsafe_allow_html=True)

taxa_media     = df["taxa_desemprego"].mean()
total_desemp   = df["desempregados"].sum()
renda_media    = df["renda_media"].mean()
uf_maior       = df.groupby("uf")["taxa_desemprego"].mean().idxmax()
taxa_uf_maior  = df.groupby("uf")["taxa_desemprego"].mean().max()
regiao_maior   = df.groupby("regiao")["taxa_desemprego"].mean().idxmax()
taxa_reg_maior = df.groupby("regiao")["taxa_desemprego"].mean().max()

anos_filt = sorted(df["ano"].unique())
if len(anos_filt) >= 2:
    t_ini = df[df["ano"] == anos_filt[0]]["taxa_desemprego"].mean()
    t_fim = df[df["ano"] == anos_filt[-1]]["taxa_desemprego"].mean()
    delta = t_fim - t_ini
    tendencia = f"{'▲' if delta > 0 else '▼'} {abs(delta):.2f} p.p. vs {anos_filt[0]}"
else:
    delta = 0
    tendencia = "–"

c1, c2, c3, c4, c5, c6 = st.columns(6)

def kpi(col, label, value, sub=""):
    col.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-sub">{sub}</div>
    </div>""", unsafe_allow_html=True)

kpi(c1, "Taxa Média Desemprego",   f"{taxa_media:.1f}%")
kpi(c2, "Total Desempregados",     f"{total_desemp/1e6:.2f}M")
kpi(c3, "Renda Média Nacional",    f"R$ {renda_media:,.0f}")
kpi(c4, "Estado Mais Afetado",     uf_maior,      f"{taxa_uf_maior:.1f}% em média")
kpi(c5, "Região Mais Afetada",     regiao_maior,  f"{taxa_reg_maior:.1f}% em média")
kpi(c6, "Evolução da Taxa",        tendencia)

st.markdown("---")

# ── Linha temporal ──────────────────────────────────────────────────────────
st.markdown('<div class="sec">📈 Evolução Temporal do Desemprego</div>', unsafe_allow_html=True)

df_tempo = (
    df.groupby(["ano", "trimestre"])
    .agg(taxa=("taxa_desemprego", "mean"), inflacao=("inflacao", "mean"))
    .reset_index()
    .sort_values(["ano", "trimestre"])
)
df_tempo["periodo"] = df_tempo["ano"].astype(str) + "-T" + df_tempo["trimestre"].astype(str)

fig_tempo = make_subplots(specs=[[{"secondary_y": True}]])
fig_tempo.add_trace(
    go.Scatter(x=df_tempo["periodo"], y=df_tempo["taxa"],
               name="Desemprego (%)", line=dict(color="#1a6ab1", width=2.5),
               fill="tozeroy", fillcolor="rgba(26,106,177,0.1)"),
    secondary_y=False)
fig_tempo.add_trace(
    go.Scatter(x=df_tempo["periodo"], y=df_tempo["inflacao"],
               name="Inflação (%)", line=dict(color="#e53935", width=1.5, dash="dot")),
    secondary_y=True)
fig_tempo.update_layout(
    height=380, plot_bgcolor="white", paper_bgcolor="white",
    legend=dict(orientation="h", y=1.1),
    xaxis_title="Período")
fig_tempo.update_yaxes(title_text="Taxa de Desemprego (%)", secondary_y=False)
fig_tempo.update_yaxes(title_text="Inflação (%)", secondary_y=True)
st.plotly_chart(fig_tempo, use_container_width=True)

if delta > 2:
    st.markdown('<div class="box-red">⚠️ O desemprego apresentou <b>alta significativa</b> no período. Períodos de crise são visíveis nos picos da série.</div>', unsafe_allow_html=True)
elif delta < -2:
    st.markdown('<div class="box-green">✅ O desemprego registrou <b>queda expressiva</b> no período, indicando recuperação econômica consistente.</div>', unsafe_allow_html=True)
else:
    st.markdown('<div class="box-yellow">🔄 O desemprego manteve-se <b>relativamente estável</b>, com pequenas oscilações sazonais.</div>', unsafe_allow_html=True)

st.markdown("---")

# ── Comparacao regional ─────────────────────────────────────────────────────
st.markdown('<div class="sec">🗺️ Comparação Regional e Estadual</div>', unsafe_allow_html=True)

col_r, col_u = st.columns(2)

with col_r:
    df_reg = df.groupby("regiao")["taxa_desemprego"].mean().sort_values().reset_index()
    fig_r = px.bar(df_reg, x="taxa_desemprego", y="regiao", orientation="h",
                   color="taxa_desemprego",
                   color_continuous_scale=["#4caf50", "#ffeb3b", "#e53935"],
                   labels={"taxa_desemprego": "Taxa Média (%)", "regiao": "Região"},
                   title="Taxa Média por Região")
    fig_r.update_layout(coloraxis_showscale=False, height=300, plot_bgcolor="white")
    st.plotly_chart(fig_r, use_container_width=True)

with col_u:
    df_uf = df.groupby("uf")["taxa_desemprego"].mean().sort_values(ascending=False).reset_index()
    fig_u = px.bar(df_uf, x="uf", y="taxa_desemprego",
                   color="taxa_desemprego",
                   color_continuous_scale=["#4caf50", "#ffeb3b", "#e53935"],
                   labels={"taxa_desemprego": "Taxa Média (%)", "uf": "Estado"},
                   title="Taxa Média por Estado")
    fig_u.update_layout(coloraxis_showscale=False, height=300, plot_bgcolor="white")
    st.plotly_chart(fig_u, use_container_width=True)

st.markdown("---")

# ── Dispersao renda x desemprego ────────────────────────────────────────────
st.markdown('<div class="sec">💰 Relação entre Renda Média e Desemprego</div>', unsafe_allow_html=True)

fig_d = px.scatter(df, x="renda_media", y="taxa_desemprego",
                   color="regiao", size="desempregados",
                   hover_data=["uf", "ano", "trimestre"],
                   labels={"renda_media": "Renda Média (R$)",
                            "taxa_desemprego": "Taxa de Desemprego (%)",
                            "regiao": "Região"},
                   title="Dispersão: Renda Média × Taxa de Desemprego",
                   color_discrete_sequence=px.colors.qualitative.Set2)
fig_d.update_layout(height=420, plot_bgcolor="white")
st.plotly_chart(fig_d, use_container_width=True)

corr = df[["renda_media", "taxa_desemprego"]].corr().iloc[0, 1]
if corr < -0.2:
    st.markdown(f'<div class="box-green">📉 Correlação de <b>{corr:.2f}</b>: estados com maior renda tendem a ter <b>menor desemprego</b>.</div>', unsafe_allow_html=True)
else:
    st.markdown(f'<div class="box-yellow">📊 Correlação de <b>{corr:.2f}</b> entre renda e desemprego no período selecionado.</div>', unsafe_allow_html=True)

st.markdown("---")

# ── Heatmap trimestral ──────────────────────────────────────────────────────
st.markdown('<div class="sec">🗓️ Heatmap Trimestral do Desemprego</div>', unsafe_allow_html=True)

df_heat = df.groupby(["ano", "trimestre"])["taxa_desemprego"].mean().reset_index()
pivot = df_heat.pivot(index="trimestre", columns="ano", values="taxa_desemprego")

fig_h, ax = plt.subplots(figsize=(14, 3.5))
sns.heatmap(pivot, annot=True, fmt=".1f", cmap="RdYlGn_r",
            linewidths=.5, ax=ax, cbar_kws={"label": "Taxa (%)"})
ax.set_title("Taxa Média de Desemprego (%) por Ano e Trimestre", fontsize=13, pad=10)
ax.set_xlabel("Ano"); ax.set_ylabel("Trimestre")
ax.set_yticklabels([f"T{i}" for i in pivot.index])
plt.tight_layout()
st.pyplot(fig_h)
plt.close()

st.markdown("---")

# ── Analise setorial ────────────────────────────────────────────────────────
st.markdown('<div class="sec">🏭 Desemprego por Setor Econômico</div>', unsafe_allow_html=True)

df_set = df.groupby(["setor_predominante", "ano"])["taxa_desemprego"].mean().reset_index()
fig_s = px.line(df_set, x="ano", y="taxa_desemprego", color="setor_predominante",
                markers=True,
                labels={"taxa_desemprego": "Taxa Média (%)", "ano": "Ano",
                        "setor_predominante": "Setor"},
                title="Evolução do Desemprego por Setor Econômico",
                color_discrete_sequence=px.colors.qualitative.Plotly)
fig_s.update_layout(height=360, plot_bgcolor="white")
st.plotly_chart(fig_s, use_container_width=True)

st.markdown("---")

# ── Ranking estados criticos ────────────────────────────────────────────────
st.markdown('<div class="sec">🚨 Ranking de Estados Críticos</div>', unsafe_allow_html=True)

df_rank = (
    df.groupby("uf")
    .agg(
        taxa_media=("taxa_desemprego", "mean"),
        desempregados_total=("desempregados", "sum"),
        renda_media_uf=("renda_media", "mean"),
        risco=("nivel_risco", lambda x: x.mode()[0]),
    )
    .sort_values("taxa_media", ascending=False)
    .reset_index()
)
df_rank["taxa_media"] = df_rank["taxa_media"].round(2)
df_rank["renda_media_uf"] = df_rank["renda_media_uf"].round(0).astype(int)
df_rank.columns = ["UF", "Taxa Média (%)", "Total Desempregados", "Renda Média (R$)", "Nível de Risco"]

def color_risco(val):
    c = {"Crítico": "background-color:#fce4ec",
         "Alto":    "background-color:#fff3e0",
         "Médio":   "background-color:#fffde7",
         "Baixo":   "background-color:#e8f5e9"}
    return c.get(val, "")

st.dataframe(
    df_rank.style.applymap(color_risco, subset=["Nível de Risco"]),
    use_container_width=True, height=380)

st.markdown("---")

# ── Conclusao executiva ─────────────────────────────────────────────────────
st.markdown('<div class="sec">📝 Conclusão Executiva</div>', unsafe_allow_html=True)

regiao_menor = df.groupby("regiao")["taxa_desemprego"].mean().idxmin()
ano_pior     = int(df.groupby("ano")["taxa_desemprego"].mean().idxmax())
ano_melhor   = int(df.groupby("ano")["taxa_desemprego"].mean().idxmin())
setor_crit   = df.groupby("setor_predominante")["taxa_desemprego"].mean().idxmax()

st.markdown(f"""
<div style="background:#f8f9fa;border-radius:12px;padding:20px 24px;font-size:.95rem;line-height:1.85;">
<b>Período analisado:</b> {ano_range[0]}–{ano_range[1]}<br>
<b>Taxa média geral:</b> {taxa_media:.1f}%<br><br>
📍 <b>Distribuição regional:</b> A região <b>{regiao_maior}</b> concentrou as maiores
taxas de desemprego, enquanto <b>{regiao_menor}</b> apresentou o melhor desempenho no período.<br><br>
📅 <b>Períodos críticos:</b> O ano <b>{ano_pior}</b> registrou os maiores índices de desemprego.
O melhor momento do período foi <b>{ano_melhor}</b>.<br><br>
🏭 <b>Análise setorial:</b> O setor de <b>{setor_crit}</b> apresentou maior vulnerabilidade,
sugerindo necessidade de políticas públicas específicas.<br><br>
💡 <b>Recomendações:</b> Investimentos em qualificação profissional, programas de inserção no
mercado formal e políticas regionais específicas para estados críticos são essenciais para
a redução estrutural do desemprego no Brasil.
</div>
""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)
st.caption("Dashboard · Python · Pandas · Streamlit · Plotly · Seaborn | Projeto G2 – Tema 4")
