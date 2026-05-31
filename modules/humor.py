import streamlit as st
from datetime import datetime, date, timedelta
from modules.utils import carregar_json, salvar_json, hoje_iso, formatar_data, nota_para_emoji

ARQUIVO = "data/humor_energia.json"


def _carregar() -> list:
    return carregar_json(ARQUIVO, [])


def _salvar(dados: list):
    salvar_json(ARQUIVO, dados)


def registrar_checkin(entrada: dict):
    dados = _carregar()
    dados = [d for d in dados if d.get("data") != entrada["data"]]
    dados.append(entrada)
    dados.sort(key=lambda x: x["data"])
    _salvar(dados)


def obter_checkin_hoje() -> dict | None:
    dados = _carregar()
    hoje = hoje_iso()
    for d in dados:
        if d.get("data") == hoje:
            return d
    return None


def obter_ultimos_dias(n: int = 7) -> list:
    dados = _carregar()
    return dados[-n:] if len(dados) >= n else dados


def pagina_checkin():
    st.title("📝 Check-in Diário")
    st.markdown("Registre como você está hoje. Sem julgamento, só observação.")

    checkin_hoje = obter_checkin_hoje()
    if checkin_hoje:
        st.success(f"✅ Você já fez o check-in de hoje! ({formatar_data(hoje_iso())})")
        with st.expander("Ver registro de hoje"):
            _exibir_checkin(checkin_hoje)
        st.markdown("---")
        if st.button("✏️ Atualizar check-in de hoje"):
            st.session_state["editar_checkin"] = True

    if not checkin_hoje or st.session_state.get("editar_checkin"):
        _formulario_checkin(checkin_hoje)

    st.markdown("---")
    st.subheader("📅 Últimos registros")
    _exibir_historico()


def _formulario_checkin(dados_anteriores: dict | None = None):
    d = dados_anteriores or {}

    with st.form("form_checkin"):
        st.markdown("### Como você está hoje?")

        col1, col2 = st.columns(2)
        with col1:
            humor = st.slider("😊 Humor", 0, 10, d.get("humor", 5),
                              help="0 = péssimo, 10 = excelente")
            energia = st.slider("⚡ Energia", 0, 10, d.get("energia", 5),
                                help="0 = esgotado, 10 = ótimo")
            estresse = st.slider("😤 Estresse", 0, 10, d.get("estresse", 5),
                                 help="0 = nenhum, 10 = máximo")
        with col2:
            irritacao = st.slider("😠 Irritação", 0, 10, d.get("irritacao", 3),
                                  help="0 = nenhuma, 10 = máxima")
            sono = st.number_input("😴 Horas de sono", 0.0, 24.0,
                                   float(d.get("sono", 7.0)), step=0.5)

        st.markdown("---")
        col3, col4, col5 = st.columns(3)
        with col3:
            atividade = st.checkbox("🏃 Fiz atividade física", value=d.get("atividade_fisica", False))
        with col4:
            autocuidado = st.checkbox("💆 Tive momento de autocuidado", value=d.get("autocuidado", False))
        with col5:
            alimentacao = st.selectbox(
                "🍽️ Alimentação",
                ["boa", "média", "ruim"],
                index=["boa", "média", "ruim"].index(d.get("alimentacao", "média"))
            )

        st.markdown("---")
        gatilho = st.text_area(
            "🔥 Principal gatilho emocional do dia",
            value=d.get("gatilho", ""),
            placeholder="O que mais mexeu com você hoje? (opcional)",
            max_chars=500
        )
        como_reagi = st.text_area(
            "💭 Como eu reagi",
            value=d.get("como_reagi", ""),
            placeholder="Descreva sua reação...",
            max_chars=500
        )
        poderia_melhorar = st.text_area(
            "🌱 Como poderia ter respondido melhor",
            value=d.get("poderia_melhorar", ""),
            placeholder="Com calma, eu poderia ter...",
            max_chars=500
        )
        observacoes = st.text_area(
            "📝 Observações livres",
            value=d.get("observacoes", ""),
            placeholder="Algo mais que queira registrar...",
            max_chars=1000
        )

        enviado = st.form_submit_button("💾 Salvar check-in", use_container_width=True)

    if enviado:
        entrada = {
            "data": hoje_iso(),
            "hora_registro": datetime.now().strftime("%H:%M"),
            "humor": humor,
            "energia": energia,
            "estresse": estresse,
            "irritacao": irritacao,
            "sono": sono,
            "atividade_fisica": atividade,
            "autocuidado": autocuidado,
            "alimentacao": alimentacao,
            "gatilho": gatilho,
            "como_reagi": como_reagi,
            "poderia_melhorar": poderia_melhorar,
            "observacoes": observacoes,
        }
        registrar_checkin(entrada)
        st.session_state.pop("editar_checkin", None)
        st.success("✅ Check-in salvo com sucesso!")
        st.balloons()
        st.rerun()


def _exibir_checkin(d: dict):
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Humor", f"{d.get('humor', '-')}/10", delta=None)
    col2.metric("Energia", f"{d.get('energia', '-')}/10")
    col3.metric("Estresse", f"{d.get('estresse', '-')}/10")
    col4.metric("Sono", f"{d.get('sono', '-')}h")

    col5, col6, col7 = st.columns(3)
    col5.metric("Irritação", f"{d.get('irritacao', '-')}/10")
    col6.metric("Alimentação", d.get("alimentacao", "-"))
    col7.metric("Atividade física", "✅" if d.get("atividade_fisica") else "❌")

    if d.get("gatilho"):
        st.info(f"**Gatilho:** {d['gatilho']}")
    if d.get("como_reagi"):
        st.info(f"**Como reagi:** {d['como_reagi']}")
    if d.get("poderia_melhorar"):
        st.success(f"**Poderia melhorar:** {d['poderia_melhorar']}")


def _exibir_historico():
    dados = obter_ultimos_dias(14)
    if not dados:
        st.info("Nenhum registro ainda. Faça seu primeiro check-in!")
        return

    for d in reversed(dados):
        data_fmt = formatar_data(d["data"])
        humor = d.get("humor", 0)
        energia = d.get("energia", 0)
        emoji_h = nota_para_emoji(humor)
        emoji_e = nota_para_emoji(energia)

        with st.expander(f"{data_fmt} — Humor {emoji_h} {humor}/10  |  Energia {emoji_e} {energia}/10"):
            _exibir_checkin(d)
