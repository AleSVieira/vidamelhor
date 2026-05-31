import streamlit as st
from datetime import datetime, date, timedelta
from modules.utils import carregar_json, salvar_json, hoje_iso, formatar_data

ARQUIVO = "data/agenda_familiar.json"

PESSOAS = ["Alexandre", "Renata", "João Vitor", "Isabela", "Família"]
TIPOS = [
    "Escola", "Prova", "Trabalho escolar", "Esporte", "Consulta médica",
    "Dentista", "Aniversário", "Feriado", "Passeio", "Viagem",
    "Reunião de pais", "Lazer", "Momento de casal", "Tempo individual",
    "Compromisso pessoal", "Outro"
]
PRIORIDADES = ["Alta", "Média", "Baixa"]
STATUS_OPCOES = ["Pendente", "Confirmado", "Feito", "Remarcado", "Cancelado"]

STATUS_COR = {
    "Pendente": "🟡",
    "Confirmado": "🔵",
    "Feito": "🟢",
    "Remarcado": "🟠",
    "Cancelado": "🔴",
}


def _carregar() -> list:
    return carregar_json(ARQUIVO, [])


def _salvar(dados: list):
    salvar_json(ARQUIVO, dados)


def proximos_eventos(n: int = 5) -> list:
    dados = _carregar()
    hoje = hoje_iso()
    futuros = [d for d in dados if d.get("data", "") >= hoje and d.get("status") not in ["Cancelado", "Feito"]]
    futuros.sort(key=lambda x: (x.get("data", ""), x.get("horario", "")))
    return futuros[:n]


def pagina_agenda():
    st.title("📅 Agenda Familiar")

    aba = st.tabs(["📋 Ver agenda", "➕ Novo compromisso", "✏️ Editar / Excluir"])

    with aba[0]:
        _ver_agenda()
    with aba[1]:
        _form_novo_compromisso()
    with aba[2]:
        _editar_excluir()


def _ver_agenda():
    col1, col2 = st.columns(2)
    with col1:
        data_inicio = st.date_input("De", value=date.today())
    with col2:
        data_fim = st.date_input("Até", value=date.today() + timedelta(days=30))

    pessoa_filtro = st.multiselect("Filtrar por pessoa", PESSOAS, default=[])

    dados = _carregar()
    filtrados = [
        d for d in dados
        if d.get("data", "") >= data_inicio.isoformat()
        and d.get("data", "") <= data_fim.isoformat()
    ]
    if pessoa_filtro:
        filtrados = [d for d in filtrados if d.get("pessoa") in pessoa_filtro]

    filtrados.sort(key=lambda x: (x.get("data", ""), x.get("horario", "")))

    if not filtrados:
        st.info("Nenhum compromisso no período selecionado.")
        return

    for ev in filtrados:
        data_fmt = formatar_data(ev.get("data", ""))
        horario = ev.get("horario", "")
        hora_txt = f" às {horario}" if horario else ""
        pessoa = ev.get("pessoa", "")
        tipo = ev.get("tipo", "")
        titulo = ev.get("titulo", tipo)
        status = ev.get("status", "Pendente")
        icone = STATUS_COR.get(status, "⚪")
        prioridade = ev.get("prioridade", "Média")

        with st.expander(f"{icone} {data_fmt}{hora_txt} — {titulo} ({pessoa})"):
            col1, col2, col3 = st.columns(3)
            col1.markdown(f"**Tipo:** {tipo}")
            col2.markdown(f"**Pessoa:** {pessoa}")
            col3.markdown(f"**Status:** {status}")
            col1.markdown(f"**Prioridade:** {prioridade}")
            col2.markdown(f"**Responsável:** {ev.get('responsavel', '-')}")
            if ev.get("observacoes"):
                st.markdown(f"**Observações:** {ev['observacoes']}")


def _form_novo_compromisso():
    st.subheader("Novo compromisso")

    with st.form("form_agenda"):
        col1, col2 = st.columns(2)
        with col1:
            data_ev = st.date_input("📅 Data", value=date.today())
            horario = st.text_input("⏰ Horário (ex: 14:30)", placeholder="opcional")
            pessoa = st.selectbox("👤 Pessoa", PESSOAS)
            tipo = st.selectbox("📌 Tipo", TIPOS)
        with col2:
            titulo = st.text_input("📝 Título / Descrição", placeholder="Ex: Prova de matemática do João")
            prioridade = st.selectbox("🎯 Prioridade", PRIORIDADES)
            responsavel = st.selectbox("🙋 Responsável", ["Alexandre", "Renata", "Ambos"])
            status = st.selectbox("✅ Status", STATUS_OPCOES)

        observacoes = st.text_area("📋 Observações", placeholder="Detalhes adicionais...", max_chars=500)

        enviado = st.form_submit_button("💾 Salvar compromisso", use_container_width=True)

    if enviado:
        if not titulo:
            st.error("Por favor, preencha o título do compromisso.")
            return
        dados = _carregar()
        novo = {
            "id": datetime.now().strftime("%Y%m%d%H%M%S"),
            "data": data_ev.isoformat(),
            "horario": horario,
            "titulo": titulo,
            "pessoa": pessoa,
            "tipo": tipo,
            "prioridade": prioridade,
            "responsavel": responsavel,
            "status": status,
            "observacoes": observacoes,
            "criado_em": datetime.now().isoformat(),
        }
        dados.append(novo)
        _salvar(dados)
        st.success(f"✅ Compromisso '{titulo}' salvo com sucesso!")
        st.rerun()


def _editar_excluir():
    dados = _carregar()
    if not dados:
        st.info("Nenhum compromisso cadastrado ainda.")
        return

    dados_ordenados = sorted(dados, key=lambda x: x.get("data", ""), reverse=True)

    opcoes = {
        f"{formatar_data(d.get('data',''))} — {d.get('titulo', d.get('tipo',''))} ({d.get('pessoa','')})": d["id"]
        for d in dados_ordenados
    }

    escolha = st.selectbox("Selecione o compromisso:", list(opcoes.keys()))
    id_escolhido = opcoes[escolha]
    item = next((d for d in dados if d["id"] == id_escolhido), None)

    if not item:
        return

    with st.form("form_editar"):
        col1, col2 = st.columns(2)
        with col1:
            data_ev = st.date_input("📅 Data", value=date.fromisoformat(item["data"]))
            horario = st.text_input("⏰ Horário", value=item.get("horario", ""))
            pessoa = st.selectbox("👤 Pessoa", PESSOAS, index=PESSOAS.index(item.get("pessoa", PESSOAS[0])))
            tipo = st.selectbox("📌 Tipo", TIPOS, index=TIPOS.index(item.get("tipo", TIPOS[0])) if item.get("tipo") in TIPOS else 0)
        with col2:
            titulo = st.text_input("📝 Título", value=item.get("titulo", ""))
            prioridade = st.selectbox("🎯 Prioridade", PRIORIDADES, index=PRIORIDADES.index(item.get("prioridade", "Média")))
            responsavel = st.selectbox("🙋 Responsável", ["Alexandre", "Renata", "Ambos"],
                                       index=["Alexandre", "Renata", "Ambos"].index(item.get("responsavel", "Alexandre")))
            status = st.selectbox("✅ Status", STATUS_OPCOES,
                                  index=STATUS_OPCOES.index(item.get("status", "Pendente")))

        observacoes = st.text_area("📋 Observações", value=item.get("observacoes", ""), max_chars=500)

        col_s, col_e = st.columns(2)
        salvar = col_s.form_submit_button("💾 Salvar alterações", use_container_width=True)
        excluir = col_e.form_submit_button("🗑️ Excluir compromisso", use_container_width=True)

    if salvar:
        for i, d in enumerate(dados):
            if d["id"] == id_escolhido:
                dados[i].update({
                    "data": data_ev.isoformat(),
                    "horario": horario,
                    "titulo": titulo,
                    "pessoa": pessoa,
                    "tipo": tipo,
                    "prioridade": prioridade,
                    "responsavel": responsavel,
                    "status": status,
                    "observacoes": observacoes,
                })
                break
        _salvar(dados)
        st.success("✅ Compromisso atualizado!")
        st.rerun()

    if excluir:
        dados = [d for d in dados if d["id"] != id_escolhido]
        _salvar(dados)
        st.success("🗑️ Compromisso excluído.")
        st.rerun()
