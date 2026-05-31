import streamlit as st
from datetime import datetime, date
from modules.utils import carregar_json, salvar_json, hoje_iso, formatar_data

ARQUIVO_REGISTROS = "data/casal.json"
ARQUIVO_PENDENCIAS = "data/casal_pendencias.json"

ROTEIRO_CONVERSA = [
    "O que está pesado para você esta semana?",
    "O que eu posso melhorar na nossa convivência?",
    "O que precisamos dividir melhor no dia a dia?",
    "O que foi bom na nossa semana?",
    "Qual momento nosso podemos criar esta semana?",
]

FRASES_COMUNICACAO = [
    "Eu me sinto sobrecarregado quando isso fica sem combinar.",
    "Podemos dividir melhor essa responsabilidade?",
    "Quero resolver isso sem brigar.",
    "Não quero discutir para ganhar, quero entender para melhorar.",
    "Quando você faz X, eu me sinto Y. Podemos conversar sobre isso?",
    "Preciso de apoio com isso, não de julgamento.",
    "Posso te pedir um favor sem virar cobrança?",
]


def _carregar_registros() -> list:
    return carregar_json(ARQUIVO_REGISTROS, [])


def _salvar_registros(dados: list):
    salvar_json(ARQUIVO_REGISTROS, dados)


def _carregar_pendencias() -> list:
    return carregar_json(ARQUIVO_PENDENCIAS, [])


def _salvar_pendencias(dados: list):
    salvar_json(ARQUIVO_PENDENCIAS, dados)


def pagina_casal():
    st.title("💑 Painel do Casal")
    st.markdown("*Alexandre & Renata — Construindo juntos com clareza e carinho.*")

    aba = st.tabs([
        "💬 Conversa Semanal",
        "📋 Pendências",
        "📅 Momentos Juntos",
        "📜 Histórico"
    ])

    with aba[0]:
        _conversa_semanal()
    with aba[1]:
        _pendencias()
    with aba[2]:
        _momentos_juntos()
    with aba[3]:
        _historico()


def _conversa_semanal():
    st.subheader("💬 Roteiro de Conversa Semanal")
    st.markdown("""
    > *Use este espaço para registrar a conversa semanal com a Renata.
    > O objetivo é resolver sem brigar, entender sem acusar, e planejar sem cobrar.*
    """)

    st.markdown("---")
    st.markdown("### 📖 Frases para usar na conversa:")
    for frase in FRASES_COMUNICACAO:
        st.markdown(f'- *"{frase}"*')

    st.markdown("---")
    st.markdown("### 📝 Registrar conversa desta semana:")

    semana_atual = date.today().isocalendar()
    chave_semana = f"{semana_atual[0]}_W{semana_atual[1]:02d}"

    registros = _carregar_registros()
    registro_semana = next((r for r in registros if r.get("semana") == chave_semana), None)

    with st.form("form_conversa"):
        respostas = {}
        for i, pergunta in enumerate(ROTEIRO_CONVERSA):
            st.markdown(f"**{i+1}. {pergunta}**")
            valor_anterior = registro_semana.get(f"resp_{i}", "") if registro_semana else ""
            respostas[f"resp_{i}"] = st.text_area(
                f"Resposta {i+1}",
                value=valor_anterior,
                placeholder="Escreva aqui com calma...",
                max_chars=500,
                label_visibility="collapsed",
                key=f"conv_{i}"
            )

        st.markdown("---")
        coisas_boas = st.text_area(
            "🌟 Coisas boas desta semana no casamento",
            value=registro_semana.get("coisas_boas", "") if registro_semana else "",
            placeholder="O que funcionou bem entre vocês?",
            max_chars=500
        )
        a_melhorar = st.text_area(
            "🌱 O que podemos melhorar (sem acusação)",
            value=registro_semana.get("a_melhorar", "") if registro_semana else "",
            placeholder="Use linguagem de 'eu' em vez de 'você'...",
            max_chars=500
        )
        momento_criado = st.text_input(
            "💛 Momento de casal planejado",
            value=registro_semana.get("momento_criado", "") if registro_semana else "",
            placeholder="Ex: Jantar no sábado, passeio no parque..."
        )

        enviado = st.form_submit_button("💾 Salvar conversa semanal", use_container_width=True)

    if enviado:
        registros = [r for r in registros if r.get("semana") != chave_semana]
        novo = {
            "semana": chave_semana,
            "data_registro": hoje_iso(),
            **respostas,
            "coisas_boas": coisas_boas,
            "a_melhorar": a_melhorar,
            "momento_criado": momento_criado,
        }
        registros.append(novo)
        _salvar_registros(registros)
        st.success("✅ Conversa da semana registrada!")
        st.balloons()
        st.rerun()


def _pendencias():
    st.subheader("📋 Pendências do Casal")
    st.markdown("Itens que precisam de atenção — sem deixar acumular.")

    pendencias = _carregar_pendencias()
    abertas = [p for p in pendencias if not p.get("resolvida")]
    resolvidas = [p for p in pendencias if p.get("resolvida")]

    with st.expander("➕ Adicionar pendência", expanded=not abertas):
        with st.form("form_pendencia"):
            descricao = st.text_input("📝 Descrição da pendência", placeholder="Ex: Combinar divisão das consultas das crianças")
            responsavel = st.selectbox("👤 Responsável principal", ["Alexandre", "Renata", "Ambos"])
            prioridade = st.selectbox("🎯 Prioridade", ["Alta", "Média", "Baixa"])
            enviado = st.form_submit_button("Adicionar", use_container_width=True)

        if enviado and descricao:
            pendencias.append({
                "id": datetime.now().strftime("%Y%m%d%H%M%S"),
                "descricao": descricao,
                "responsavel": responsavel,
                "prioridade": prioridade,
                "resolvida": False,
                "criado_em": hoje_iso(),
            })
            _salvar_pendencias(pendencias)
            st.rerun()

    st.markdown("---")
    if abertas:
        st.markdown(f"**Em aberto ({len(abertas)}):**")
        for p in abertas:
            col1, col2 = st.columns([5, 1])
            with col1:
                st.markdown(f"- {p.get('prioridade','') == 'Alta' and '🔴' or p.get('prioridade','') == 'Média' and '🟡' or '🟢'} **{p['descricao']}** — *{p.get('responsavel', '')}*")
            with col2:
                if st.button("✅", key=f"res_{p['id']}", help="Marcar como resolvido"):
                    for item in pendencias:
                        if item["id"] == p["id"]:
                            item["resolvida"] = True
                            item["resolvida_em"] = hoje_iso()
                    _salvar_pendencias(pendencias)
                    st.rerun()
    else:
        st.success("🎉 Nenhuma pendência em aberto! Ótimo trabalho!")

    if resolvidas:
        with st.expander(f"✅ Resolvidas ({len(resolvidas)})"):
            for p in resolvidas[-10:]:
                st.markdown(f"- ~~{p['descricao']}~~ — {formatar_data(p.get('resolvida_em', p.get('criado_em', '')))}")


def _momentos_juntos():
    st.subheader("💛 Momentos de Casal")
    st.markdown("Registre e planeje momentos só de vocês dois.")

    arq = "data/momentos_casal.json"
    momentos = carregar_json(arq, [])

    with st.form("form_momento"):
        col1, col2 = st.columns(2)
        with col1:
            data_m = st.date_input("📅 Data", value=date.today())
            tipo_m = st.selectbox("💑 Tipo", [
                "Jantar a dois", "Passeio", "Filme em casa", "Conversa especial",
                "Viagem", "Atividade nova", "Momento de carinho", "Outro"
            ])
        with col2:
            descricao_m = st.text_input("📝 Descrição", placeholder="Ex: Jantar no restaurante italiano")
            planejado = st.checkbox("📌 Planejado (ainda vai acontecer)", value=True)

        observacoes_m = st.text_area("💭 Como foi / o que planejamos", placeholder="Escreva aqui...", max_chars=500)
        enviado = st.form_submit_button("💾 Salvar momento", use_container_width=True)

    if enviado and descricao_m:
        momentos.append({
            "id": datetime.now().strftime("%Y%m%d%H%M%S"),
            "data": data_m.isoformat(),
            "tipo": tipo_m,
            "descricao": descricao_m,
            "planejado": planejado,
            "observacoes": observacoes_m,
            "criado_em": datetime.now().isoformat(),
        })
        salvar_json(arq, momentos)
        st.success("💛 Momento salvo!")
        st.rerun()

    st.markdown("---")
    if momentos:
        futuros = [m for m in momentos if m.get("planejado") and m.get("data", "") >= hoje_iso()]
        passados = [m for m in momentos if not m.get("planejado") or m.get("data", "") < hoje_iso()]

        if futuros:
            st.markdown("**Próximos momentos planejados:**")
            for m in sorted(futuros, key=lambda x: x.get("data", "")):
                st.info(f"💛 {formatar_data(m['data'])} — {m['descricao']} ({m['tipo']})")

        if passados:
            with st.expander(f"Momentos vividos ({len(passados)})"):
                for m in sorted(passados, key=lambda x: x.get("data", ""), reverse=True)[:10]:
                    st.markdown(f"- {formatar_data(m['data'])} — {m['descricao']}")
                    if m.get("observacoes"):
                        st.caption(m["observacoes"])


def _historico():
    st.subheader("📜 Histórico de Conversas")
    registros = _carregar_registros()

    if not registros:
        st.info("Nenhuma conversa registrada ainda.")
        return

    for reg in sorted(registros, key=lambda x: x.get("semana", ""), reverse=True):
        semana = reg.get("semana", "")
        data_reg = formatar_data(reg.get("data_registro", ""))

        with st.expander(f"Semana {semana} — registrada em {data_reg}"):
            for i, pergunta in enumerate(ROTEIRO_CONVERSA):
                resp = reg.get(f"resp_{i}", "")
                if resp:
                    st.markdown(f"**{pergunta}**")
                    st.markdown(f"> {resp}")

            if reg.get("coisas_boas"):
                st.success(f"🌟 **Coisas boas:** {reg['coisas_boas']}")
            if reg.get("a_melhorar"):
                st.warning(f"🌱 **A melhorar:** {reg['a_melhorar']}")
            if reg.get("momento_criado"):
                st.info(f"💛 **Momento planejado:** {reg['momento_criado']}")
