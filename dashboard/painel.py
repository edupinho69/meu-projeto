import streamlit as st
import consultas

st.set_page_config(page_title="Música e saúde", layout="wide")
st.title("A influência da música na saúde")
st.caption("Análise de indicadores físicos durante a prática musical e de saúde mental autorrelatada em hábitos de escuta.")

try:
    faixas = consultas.faixas_etarias()
    opcoes = ["Todas"] + faixas["faixa_etaria"].tolist()
    faixa = st.sidebar.selectbox("Faixa etária", opcoes)
    dados = consultas.influencia_por_faixa(None if faixa == "Todas" else faixa)
    pratica = consultas.pratica_musical()
    habitos = consultas.habitos_musicais()

    st.subheader("Comparação por faixa etária")
    st.dataframe(dados, use_container_width=True, hide_index=True)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Prática musical e indicadores físicos")
        st.bar_chart(pratica, x="faixa_etaria", y=["media_batimentos", "media_pressao", "media_estresse"])
        st.caption("Fonte: conjunto Música. Medidas registradas durante a prática de instrumentos.")
    with col2:
        st.subheader("Hábitos musicais e saúde mental")
        st.bar_chart(habitos, x="faixa_etaria", y=["media_ansiedade", "media_depressao", "media_insonia", "media_toc"])
        st.caption("Fonte: pesquisa MxMH. Indicadores autorrelatados pelos participantes.")

    st.subheader("Interpretação")
    st.info("As bases representam grupos diferentes de pessoas. A comparação é agregada por faixa etária e não permite concluir causalidade nem relacionar um respondente da pesquisa a um aluno da outra base.")
    st.caption(f"Registros agregados de prática: {int(pratica['total_registros'].sum())} | Registros agregados de hábitos: {int(habitos['total_registros'].sum())}")
except Exception as erro:
    st.error("Não foi possível consultar a camada Ouro. Execute o pipeline e confirme a configuração do DuckDB/dbt.")
    st.exception(erro)
