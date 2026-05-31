import streamlit as st
from datetime import datetime, date
from modules.utils import carregar_json, salvar_json, hoje_iso, formatar_data, calcular_idade

ARQUIVO = "data/atividades_criancas.json"

FILHOS = {
    "joao": {
        "nome": "João Vitor",
        "nascimento": "2014-05-31",
        "signo": "Gêmeos",
        "emoji": "👦",
    },
    "isabela": {
        "nome": "Isabela",
        "nascimento": "2017-03-01",
        "signo": "Peixes",
        "emoji": "👧",
    },
}

TIPOS_ATIVIDADE = [
    "Prova", "Trabalho escolar", "Reunião de pais", "Esporte",
    "Consulta médica", "Dentista", "Atividade extracurricular",
    "Leitura", "Tarefa de casa", "Tempo individual com pai",
    "Aniversário de amigo", "Passeio escolar", "Outro"
]

CHECKLIST_SEMANAL = [
    "Verificar mochila",
    "Verificar material escolar",
    "Verificar uniforme",
    "Verificar agenda escolar",
    "Verificar provas da semana",
    "Verificar trabalhos pendentes",
    "Planejar tempo individual com o pai",
    "Verificar atividades extracurriculares",
]


def _carregar() -> dict:
    return carregar_json(ARQUIVO, {"joao": [], "isabela": [], "checklist": {}})


def _salvar(dados: dict):
    salvar_json(ARQUIVO, dados)


def pagina_criancas():
    st.title("👶 Painel das Crianças")

    aba_joao, aba_isabela, aba_checklist = st.tabs([
        "👦 João Vitor",
        "👧 Isabela",
        "✅ Checklist Semanal"
    ])

    with aba_joao:
        _painel_filho("joao")
    with aba_isabela:
        _painel_filho("isabela")
    with aba_checklist:
        _checklist_semanal()


def _painel_filho(chave: str):
    filho = FILHOS[chave]
    nome = filho["nome"]
    nasc = filho["nascimento"]
    idade = calcular_idade(nasc)
    emoji = filho["emoji"]
    signo = filho["signo"]

    col1, col2, col3 = st.columns(3)
    col1.metric(f"{emoji} {nome}", f"{idade} anos")
    col2.metric("Nascimento", formatar_data(nasc))
    col3.metric("Signo", f"♊ {signo}" if chave == "joao" else f"♓ {signo}")

    st.markdown("---")

    sub_aba = st.tabs(["📋 Atividades", "➕ Nova atividade", "💛 Anotações"])

    with sub_aba[0]:
        _listar_atividades(chave)
    with sub_aba[1]:
        _form_atividade(chave, nome)
    with sub_aba[2]:
        _anotacoes_filho(chave, nome)


def _listar_atividades(chave: str):
    dados = _carregar()
    atividades = dados.get(chave, [])

    if not atividades:
        st.info("Nenhuma atividade cadastrada ainda.")
        return

    col1, col2 = st.columns(2)
    with col1:
        data_inicio = st.date_input(f"De ({chave})", value=date.today(), key=f"di_{chave}")
    with col2:
        data_fim = st.date_input(f"Até ({chave})", value=date(date.today().year, 12, 31), key=f"df_{chave}")

    filtradas = [
        a for a in atividades
        if a.get("data", "") >= data_inicio.isoformat()
        and a.get("data", "") <= data_fim.isoformat()
    ]
    filtradas.sort(key=lambda x: x.get("data", ""))

    if not filtradas:
        st.info("Nenhuma atividade no período.")
        return

    for at in filtradas:
        status_icone = "✅" if at.get("feito") else "⏳"
        data_fmt = formatar_data(at.get("data", ""))
        tipo = at.get("tipo", "")
        desc = at.get("descricao", tipo)

        with st.expander(f"{status_icone} {data_fmt} — {desc}"):
            col1, col2 = st.columns(2)
            col1.markdown(f"**Tipo:** {tipo}")
            col2.markdown(f"**Feito:** {'Sim ✅' if at.get('feito') else 'Não ⏳'}")
            if at.get("horario"):
                st.markdown(f"**Horário:** {at['horario']}")
            if at.get("observacoes"):
                st.markdown(f"**Obs:** {at['observacoes']}")
            if at.get("notas_positivas"):
                st.success(f"**Pontos positivos:** {at['notas_positivas']}")
            if at.get("dificuldades"):
                st.warning(f"**Dificuldades:** {at['dificuldades']}")


def _form_atividade(chave: str, nome: str):
    st.subheader(f"Nova atividade — {nome}")

    with st.form(f"form_ativ_{chave}"):
        col1, col2 = st.columns(2)
        with col1:
            data_ev = st.date_input("📅 Data", value=date.today(), key=f"data_ativ_{chave}")
            tipo = st.selectbox("📌 Tipo", TIPOS_ATIVIDADE, key=f"tipo_{chave}")
            horario = st.text_input("⏰ Horário", placeholder="opcional", key=f"hor_{chave}")
        with col2:
            descricao = st.text_input("📝 Descrição", placeholder=f"Ex: Prova de português do {nome}", key=f"desc_{chave}")
            feito = st.checkbox("✅ Já foi feito/realizado", key=f"feito_{chave}")

        notas_positivas = st.text_area("⭐ Pontos positivos", placeholder="O que foi bem...", max_chars=300, key=f"pos_{chave}")
        dificuldades = st.text_area("⚠️ Dificuldades", placeholder="O que foi difícil...", max_chars=300, key=f"dif_{chave}")
        observacoes = st.text_area("📋 Observações", placeholder="Outras anotações...", max_chars=500, key=f"obs_{chave}")

        enviado = st.form_submit_button("💾 Salvar atividade", use_container_width=True)

    if enviado:
        dados = _carregar()
        nova = {
            "id": datetime.now().strftime("%Y%m%d%H%M%S"),
            "data": data_ev.isoformat(),
            "horario": horario,
            "tipo": tipo,
            "descricao": descricao or tipo,
            "feito": feito,
            "notas_positivas": notas_positivas,
            "dificuldades": dificuldades,
            "observacoes": observacoes,
            "criado_em": datetime.now().isoformat(),
        }
        if chave not in dados:
            dados[chave] = []
        dados[chave].append(nova)
        _salvar(dados)
        st.success(f"✅ Atividade salva para {nome}!")
        st.rerun()


def _anotacoes_filho(chave: str, nome: str):
    st.subheader(f"Anotações sobre {nome}")
    arq_anotacoes = f"data/anotacoes_{chave}.json"
    anotacoes = carregar_json(arq_anotacoes, {"texto": "", "atualizado_em": ""})

    texto_atual = st.text_area(
        f"Espaço livre para anotações sobre {nome}",
        value=anotacoes.get("texto", ""),
        height=300,
        placeholder=f"Escreva aqui observações sobre {nome}: comportamento, saúde, escola, emoções, sonhos, conquistas...",
        max_chars=3000,
        key=f"anotacoes_{chave}"
    )

    if st.button(f"💾 Salvar anotações de {nome}", key=f"btn_anotacoes_{chave}"):
        salvar_json(arq_anotacoes, {
            "texto": texto_atual,
            "atualizado_em": datetime.now().isoformat(),
        })
        st.success("✅ Anotações salvas!")


def _checklist_semanal():
    st.subheader("✅ Checklist Semanal das Crianças")
    st.markdown("Use esta lista toda semana para não deixar nada passar.")

    dados = _carregar()
    semana_atual = date.today().isocalendar()[:2]
    chave_semana = f"{semana_atual[0]}_W{semana_atual[1]:02d}"

    checklist_estado = dados.get("checklist", {}).get(chave_semana, {})

    st.markdown(f"**Semana:** {chave_semana.replace('_', ' — ')}")
    st.markdown("---")

    novos_estados = {}
    for item in CHECKLIST_SEMANAL:
        marcado = checklist_estado.get(item, False)
        novo = st.checkbox(item, value=marcado, key=f"check_{chave_semana}_{item}")
        novos_estados[item] = novo

    if st.button("💾 Salvar checklist", use_container_width=True):
        if "checklist" not in dados:
            dados["checklist"] = {}
        dados["checklist"][chave_semana] = novos_estados
        _salvar(dados)
        st.success("✅ Checklist salvo!")

    concluidos = sum(1 for v in novos_estados.values() if v)
    total = len(novos_estados)
    st.progress(concluidos / total if total else 0)
    st.caption(f"{concluidos}/{total} itens verificados")
