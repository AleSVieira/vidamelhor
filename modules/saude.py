import streamlit as st
from datetime import datetime, date
from modules.utils import carregar_json, salvar_json, hoje_iso, formatar_data

ARQUIVO = "data/saude.json"

EXAMES_SUGERIDOS = [
    ("Hemograma completo", "Avaliação geral do sangue"),
    ("Glicemia em jejum", "Verificar açúcar no sangue"),
    ("Hemoglobina glicada (HbA1c)", "Controle de glicemia a longo prazo"),
    ("Insulina em jejum", "Verificar resistência à insulina"),
    ("Colesterol total e frações (LDL, HDL)", "Saúde cardiovascular"),
    ("Triglicérides", "Gordura no sangue"),
    ("TSH", "Função da tireoide"),
    ("T4 livre", "Hormônio tireoidiano"),
    ("Vitamina D (25-OH)", "Deficiência muito comum, afeta humor e energia"),
    ("Vitamina B12", "Essencial para energia e sistema nervoso"),
    ("Ferritina e ferro sérico", "Reservas de ferro — impacta energia"),
    ("Testosterona total e livre", "Hormônio masculino — afeta energia, humor e libido"),
    ("SHBG", "Relacionado à testosterona"),
    ("Prolactina", "Hormônio hipofisário"),
    ("LH e FSH", "Hormônios reprodutivos"),
    ("TGO e TGP", "Função hepática"),
    ("GGT", "Função hepática e uso de álcool"),
    ("Creatinina e ureia", "Função renal"),
    ("PCR (proteína C reativa)", "Marcador de inflamação"),
    ("Ácido úrico", "Gota e inflamação"),
]

PERGUNTAS_MEDICO = [
    "Meu cansaço pode estar relacionado à qualidade do sono?",
    "Vale investigar a tireoide? (TSH e T4 livre)",
    "Seria bom verificar vitamina D, B12 e ferritina?",
    "Vale checar testosterona, dado meu nível de energia e humor?",
    "Meu nível de estresse pode estar afetando meu corpo e humor?",
    "Preciso avaliar ansiedade ou depressão com um profissional?",
    "Minha alimentação pode estar gerando queda de energia?",
    "Vale fazer uma avaliação com endocrinologista?",
    "Seria útil acompanhamento com psicólogo para gerenciar estresse?",
]

AVISO_MEDICO = """
⚠️ **Aviso importante:** Este sistema **não fornece diagnóstico médico**.
As informações aqui são apenas para organização pessoal e para facilitar conversas com profissionais de saúde.

Sempre que houver sintomas persistentes, consulte:
- Clínico geral
- Endocrinologista
- Psicólogo / Psiquiatra
- Nutricionista
"""


def _carregar() -> list:
    return carregar_json(ARQUIVO, [])


def _salvar(dados: list):
    salvar_json(ARQUIVO, dados)


def pagina_saude():
    st.title("🏥 Saúde Preventiva")

    st.warning(AVISO_MEDICO)

    aba = st.tabs([
        "📊 Registro Diário",
        "🔬 Exames",
        "❓ Perguntas pro Médico",
        "📋 Sintomas",
        "📜 Histórico"
    ])

    with aba[0]:
        _registro_saude()
    with aba[1]:
        _painel_exames()
    with aba[2]:
        _perguntas_medico()
    with aba[3]:
        _registro_sintomas()
    with aba[4]:
        _historico_saude()


def _registro_saude():
    st.subheader("📊 Registro de Saúde — Hoje")
    dados = _carregar()
    hoje = hoje_iso()
    reg_hoje = next((d for d in dados if d.get("data") == hoje and d.get("tipo") == "diario"), None)

    with st.form("form_saude"):
        col1, col2 = st.columns(2)
        with col1:
            sono_h = st.number_input("😴 Horas de sono", 0.0, 24.0, float(reg_hoje.get("sono", 7.0) if reg_hoje else 7.0), step=0.5)
            agua_litros = st.number_input("💧 Água ingerida (litros)", 0.0, 10.0, float(reg_hoje.get("agua", 1.5) if reg_hoje else 1.5), step=0.1)
            cafeina = st.selectbox("☕ Cafeína", ["Nenhuma", "Moderada (1-2 cafés)", "Alta (3+ cafés/bebidas)"],
                                   index=["Nenhuma", "Moderada (1-2 cafés)", "Alta (3+ cafés/bebidas)"].index(reg_hoje.get("cafeina", "Moderada (1-2 cafés)")) if reg_hoje else 1)
        with col2:
            atividade = st.selectbox("🏃 Atividade física", ["Nenhuma", "Leve (caminhada)", "Moderada (30-45min)", "Intensa (1h+)"],
                                     index=["Nenhuma", "Leve (caminhada)", "Moderada (30-45min)", "Intensa (1h+)"].index(reg_hoje.get("atividade", "Nenhuma")) if reg_hoje else 0)
            alimentacao = st.selectbox("🍽️ Qualidade da alimentação", ["Boa", "Regular", "Ruim"],
                                       index=["Boa", "Regular", "Ruim"].index(reg_hoje.get("alimentacao", "Regular")) if reg_hoje else 1)
            peso = st.number_input("⚖️ Peso (kg, opcional)", 0.0, 300.0, float(reg_hoje.get("peso", 0.0) if reg_hoje else 0.0), step=0.1, help="Deixe 0 se não quiser registrar")

        estresse_nivel = st.slider("😤 Nível de estresse hoje", 0, 10, reg_hoje.get("estresse", 5) if reg_hoje else 5)
        observacoes = st.text_area("📝 Observações", value=reg_hoje.get("observacoes", "") if reg_hoje else "", placeholder="Como seu corpo está se sentindo hoje?", max_chars=500)

        enviado = st.form_submit_button("💾 Salvar registro", use_container_width=True)

    if enviado:
        dados = [d for d in dados if not (d.get("data") == hoje and d.get("tipo") == "diario")]
        dados.append({
            "tipo": "diario",
            "data": hoje,
            "hora": datetime.now().strftime("%H:%M"),
            "sono": sono_h,
            "agua": agua_litros,
            "cafeina": cafeina,
            "atividade": atividade,
            "alimentacao": alimentacao,
            "peso": peso if peso > 0 else None,
            "estresse": estresse_nivel,
            "observacoes": observacoes,
        })
        _salvar(dados)
        st.success("✅ Registro salvo!")
        st.rerun()


def _painel_exames():
    st.subheader("🔬 Exames — Para conversar com seu médico")
    st.markdown("""
    > Esta lista é apenas um **guia para conversa com seu médico**.
    > Não indica que você precisa de todos estes exames. O profissional de saúde é quem decide.
    """)

    arq_exames = "data/saude_exames.json"
    exames_feitos = carregar_json(arq_exames, {})

    for exame, descricao in EXAMES_SUGERIDOS:
        dados_exame = exames_feitos.get(exame, {})
        feito = dados_exame.get("feito", False)
        icone = "✅" if feito else "⬜"

        with st.expander(f"{icone} {exame}"):
            st.caption(descricao)
            col1, col2 = st.columns(2)
            with col1:
                novo_feito = st.checkbox("Já realizei este exame", value=feito, key=f"exame_{exame}")
                if novo_feito != feito:
                    exames_feitos[exame] = {**dados_exame, "feito": novo_feito, "atualizado_em": hoje_iso()}
                    salvar_json(arq_exames, exames_feitos)
                    st.rerun()
            with col2:
                data_realizado = dados_exame.get("data_realizado", "")
                nova_data = st.text_input("Data realizado", value=data_realizado, placeholder="DD/MM/AAAA", key=f"data_ex_{exame}")
                if nova_data != data_realizado:
                    exames_feitos[exame] = {**dados_exame, "data_realizado": nova_data}
                    salvar_json(arq_exames, exames_feitos)

            resultado = dados_exame.get("resultado", "")
            novo_resultado = st.text_input("Resultado / Observação", value=resultado, placeholder="Ex: TSH = 2.1 (normal)", key=f"res_{exame}")
            if novo_resultado != resultado:
                exames_feitos[exame] = {**dados_exame, "resultado": novo_resultado}
                salvar_json(arq_exames, exames_feitos)

    total = len(EXAMES_SUGERIDOS)
    feitos = sum(1 for e in exames_feitos.values() if e.get("feito"))
    st.progress(feitos / total if total else 0)
    st.caption(f"{feitos}/{total} exames realizados")


def _perguntas_medico():
    st.subheader("❓ Perguntas para levar ao médico")
    st.markdown("""
    > Estas perguntas podem ajudar a tornar sua consulta mais produtiva.
    > Adapte conforme sua realidade.
    """)

    for pergunta in PERGUNTAS_MEDICO:
        st.markdown(f"- {pergunta}")

    st.markdown("---")
    st.markdown("**Suas próprias perguntas:**")
    arq = "data/saude_perguntas.json"
    dados_perg = carregar_json(arq, {"perguntas": ""})

    with st.form("form_perguntas"):
        texto = st.text_area(
            "Escreva aqui suas perguntas para a próxima consulta",
            value=dados_perg.get("perguntas", ""),
            height=200,
            max_chars=2000
        )
        if st.form_submit_button("💾 Salvar perguntas", use_container_width=True):
            salvar_json(arq, {"perguntas": texto, "atualizado_em": hoje_iso()})
            st.success("✅ Perguntas salvas!")


def _registro_sintomas():
    st.subheader("📋 Registro de Sintomas")
    st.markdown("""
    > Registre sintomas recorrentes para levar ao médico.
    > **Não é diagnóstico.** É apenas um histórico para facilitar a consulta.
    """)

    arq = "data/saude_sintomas.json"
    sintomas = carregar_json(arq, [])

    with st.form("form_sintoma"):
        col1, col2 = st.columns(2)
        with col1:
            data_sint = st.date_input("📅 Data", value=date.today())
            sintoma = st.text_input("🤒 Sintoma", placeholder="Ex: Cansaço intenso pela manhã")
            intensidade = st.slider("Intensidade", 1, 10, 5)
        with col2:
            duracao = st.text_input("⏱️ Duração", placeholder="Ex: 3 dias, recorrente")
            contexto = st.text_area("📝 Contexto", placeholder="O que aconteceu antes? Como estava?", max_chars=300)

        enviado = st.form_submit_button("💾 Registrar sintoma", use_container_width=True)

    if enviado and sintoma:
        sintomas.append({
            "id": datetime.now().strftime("%Y%m%d%H%M%S"),
            "data": data_sint.isoformat(),
            "sintoma": sintoma,
            "intensidade": intensidade,
            "duracao": duracao,
            "contexto": contexto,
        })
        salvar_json(arq, sintomas)
        st.success("✅ Sintoma registrado!")
        st.rerun()

    if sintomas:
        st.markdown("---")
        st.markdown("**Últimos sintomas registrados:**")
        for s in sorted(sintomas, key=lambda x: x.get("data", ""), reverse=True)[:10]:
            st.markdown(f"- **{formatar_data(s['data'])}** — {s['sintoma']} (intensidade: {s['intensidade']}/10)")
            if s.get("contexto"):
                st.caption(s["contexto"])


def _historico_saude():
    st.subheader("📜 Histórico de Saúde")
    dados = _carregar()
    diarios = [d for d in dados if d.get("tipo") == "diario"]

    if not diarios:
        st.info("Nenhum registro de saúde ainda.")
        return

    for reg in sorted(diarios, key=lambda x: x.get("data", ""), reverse=True)[:20]:
        data_fmt = formatar_data(reg["data"])
        with st.expander(f"📅 {data_fmt}"):
            col1, col2, col3 = st.columns(3)
            col1.metric("Sono", f"{reg.get('sono', '-')}h")
            col2.metric("Água", f"{reg.get('agua', '-')}L")
            col3.metric("Estresse", f"{reg.get('estresse', '-')}/10")
            st.markdown(f"**Atividade:** {reg.get('atividade', '-')} | **Alimentação:** {reg.get('alimentacao', '-')} | **Cafeína:** {reg.get('cafeina', '-')}")
            if reg.get("observacoes"):
                st.caption(reg["observacoes"])
