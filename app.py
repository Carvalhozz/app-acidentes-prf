import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Acidentes PRF — Brasil",
    page_icon="🚗",
    layout="wide"
)

@st.cache_data
def carregar_dados():
    def url_drive(id):
        return f"https://drive.google.com/uc?id={id}"

    df2018 = pd.read_csv(url_drive("1QEoJT2OrOLhXcAulfbTBkWI8Nt0CXgYR"), encoding='latin-1', sep=';')
    df2019 = pd.read_csv(url_drive("1dXGDbqlXJn4m8gxqMt5O93AbYXoWMY0R"), encoding='latin-1', sep=';')
    df2020 = pd.read_csv(url_drive("1pSdEaYAIGHfRROBMqTn7Y1skmC3SO978"), encoding='latin-1', sep=';')
    df2021 = pd.read_csv(url_drive("1Op2A9QuBcR6NEwBgj_0QerHUG_OgIfay"), encoding='latin-1', sep=';')

    df = pd.concat([df2018, df2019, df2020, df2021], ignore_index=True)
    df['data_inversa'] = pd.to_datetime(df['data_inversa'])
    df['ano'] = df['data_inversa'].dt.year
    df['mes'] = df['data_inversa'].dt.month
    df['mortos'] = pd.to_numeric(df['mortos'], errors='coerce').fillna(0).astype(int)
    df['feridos_graves'] = pd.to_numeric(df['feridos_graves'], errors='coerce').fillna(0).astype(int)
    return df

df = carregar_dados()

st.title("Acidentes nas Rodovias Federais Brasileiras")
st.markdown("Análise de acidentes registrados pela PRF entre 2018 e 2021")

st.sidebar.header("Filtros")
anos = st.sidebar.multiselect(
    "Ano", options=sorted(df['ano'].unique()),
    default=sorted(df['ano'].unique())
)
estados = st.sidebar.multiselect(
    "Estado", options=sorted(df['uf'].dropna().unique()),
    default=sorted(df['uf'].dropna().unique())
)

df_filtrado = df[df['ano'].isin(anos) & df['uf'].isin(estados)]

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total de acidentes", f"{len(df_filtrado):,}")
col2.metric("Total de mortos", f"{df_filtrado['mortos'].sum():,}")
col3.metric("Feridos graves", f"{df_filtrado['feridos_graves'].sum():,}")
col4.metric("Estados selecionados", len(estados))

st.divider()

col1, col2 = st.columns(2)

with col1:
    st.subheader("Acidentes por estado")
    acid_estado = df_filtrado['uf'].value_counts().reset_index()
    acid_estado.columns = ['estado', 'total']
    fig = px.bar(acid_estado, x='estado', y='total',
                 color='total', color_continuous_scale='Reds')
    fig.update_layout(showlegend=False, coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Top 10 causas")
    top_causas = df_filtrado['causa_acidente'].value_counts().head(10).reset_index()
    top_causas.columns = ['causa', 'total']
    fig = px.bar(top_causas, y='causa', x='total',
                 orientation='h', color='total',
                 color_continuous_scale='Oranges')
    fig.update_layout(showlegend=False, coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Acidentes por dia da semana")
ordem = ['segunda-feira','terça-feira','quarta-feira',
         'quinta-feira','sexta-feira','sábado','domingo']
dia_semana = df_filtrado['dia_semana'].value_counts().reindex(ordem).reset_index()
dia_semana.columns = ['dia', 'total']
fig = px.bar(dia_semana, x='dia', y='total', color='total',
             color_continuous_scale='Blues')
fig.update_layout(coloraxis_showscale=False)
st.plotly_chart(fig, use_container_width=True)

st.subheader("Mortos por ano")
mortos_ano = df_filtrado.groupby('ano')['mortos'].sum().reset_index()
fig = px.line(mortos_ano, x='ano', y='mortos', markers=True,
              color_discrete_sequence=['#D85A30'])
st.plotly_chart(fig, use_container_width=True)

st.caption("Fonte: Polícia Rodoviária Federal (PRF) — dados públicos")