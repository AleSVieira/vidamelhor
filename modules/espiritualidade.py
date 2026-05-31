import streamlit as st
from datetime import datetime, date
from modules.utils import carregar_json, salvar_json, hoje_iso, formatar_data, frase_do_dia

ARQUIVO = "data/espiritualidade.json"

REFLEXOES_NUMEROLOGICAS = {
    1: "Dia de iniciar. Foque no começo, não na perfeição.",
    2: "Dia de equilíbrio. Cuide das suas relações com atenção.",
    3: "Dia de expressão. Comunique o que sente com clareza.",
    4: "Dia de estrutura. Organize algo que está solto.",
    5: "Dia de movimento. Experimente algo diferente.",
    6: "Dia de cuidado. Cuide de quem você ama e de si mesmo.",
    7: "Dia de reflexão. Reserve um momento de silêncio.",
    8: "Dia de força. Enfrente o que tem adiado.",
    9: "Dia de encerramento. Deixe ir o que já não serve.",
    11: "Dia de intuição. Preste atenção nos detalhes.",
    22: "Dia de construção. Um passo firme vale mais que cem impulsivos.",
    33: "Dia de amor. Doe sem esperar, receba sem cobrar.",
}

SIGNOS_INFO = {
    "Aquário": {
        "elemento": "Ar",
        "qualidade": "Inovador, independente, humanitário",
        "desafio": "Pode se distanciar emocionalmente. Cuidado com frieza.",
        "dica": "Conecte sua mente brilhante com o coração das pessoas ao redor.",
    },
    "Touro": {
        "elemento": "Terra",
        "qualidade": "Estável, leal, perseverante",
        "desafio": "Pode ser teimoiso. Abertura ao novo é crescimento.",
        "dica": "Seu amor pela estabilidade é força. Use-a para criar segurança, não resistência.",
    },
    "Gêmeos": {
        "elemento": "Ar",
        "qualidade": "Curioso, comunicativo, adaptável",
        "desafio": "Pode se dispersar. Foco é um superpoder.",
        "dica": "Sua mente rápida é incrível. Escolha uma direção por vez.",
    },
    "Peixes": {
        "elemento": "Água",
        "qualidade": "Sensível, criativo, empático",
        "desafio": "Pode absorver o que não é seu. Cuidado com os limites.",
        "dica": "Sua sensibilidade é um dom. Proteja-a com gentileza.",
    },
}

MEDITACAO_GUIADA = """
**Meditação de 5 minutos — Respiração e Presença**

1. Sente-se confortavelmente. Feche os olhos.
2. Respire fundo pelo nariz por **4 segundos**.
3. Segure por **4 segundos**.
4. Solte lentamente pela boca por **6 segundos**.
5. Repita 5 vezes.
6. Ao abrir os olhos, pergunte: *"O que eu escolho sentir agora?"*

> *Você não precisa resolver tudo hoje. Precisa apenas estar presente.*
"""


def _calcular_numero_dia() -> int:
    hoje = date.today()
    soma = sum(int(d) for d in str(hoje).replace("-", ""))
    while soma > 9 and soma not in (11, 22, 33):
        soma = sum(int(d) for d in str(soma))
    return soma


def _carregar() -> list:
    return carregar_json(ARQUIVO, [])


def _salvar(dados: list):
    salvar_json(ARQUIVO, dados)


def pagina_espiritualidade():
    st.title("🙏 Espiritualidade Simbólica")
    st.markdown("""
    > *Espaço de reflexão, gratidão e renovação interior.*
    > *Aqui, astrologia e numerologia são usadas apenas como inspiração simbólica — não como verdade absoluta.*
    """)

    aba = st.tabs([
        "✨ Frase & Reflexão",
        "🙌 Gratidão Diária",
        "🧘 Meditação",
        "🔮 Reflexão Simbólica",
        "📜 Histórico"
    ])

    with aba[0]:
        _frase_reflexao()
    with aba[1]:
        _gratidao_diaria()
    with aba[2]:
        _meditacao()
    with aba[3]:
        _reflexao_simbolica()
    with aba[4]:
        _historico()


def _frase_reflexao():
    st.subheader("✨ Frase do dia")

    frase = frase_do_dia()
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 16px;
        padding: 30px;
        text-align: center;
        font-size: 1.3rem;
        font-style: italic;
        margin: 20px 0;
        box-shadow: 0 4px 15px rgba(102,126,234,0.4);
    ">
        "{frase}"
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("💭 Minha reflexão sobre esta frase")

    arq = "data/reflexoes_frases.json"
    reflexoes = carregar_json(arq, {})
    hoje = hoje_iso()
    reflexao_hoje = reflexoes.get(hoje, "")

    with st.form("form_reflexao_frase"):
        texto = st.text_area(
            "O que esta frase desperta em você hoje?",
            value=reflexao_hoje,
            placeholder="Escreva livremente, sem julgamento...",
            height=150,
            max_chars=1000
        )
        if st.form_submit_button("💾 Salvar reflexão", use_container_width=True):
            reflexoes[hoje] = texto
            salvar_json(arq, reflexoes)
            st.success("✅ Reflexão salva!")


def _gratidao_diaria():
    st.subheader("🙌 Gratidão Diária")
    st.markdown("""
    > *Gratidão não resolve tudo, mas muda o ângulo de tudo.*
    > Escreva 3 coisas pelas quais você é grato hoje — podem ser simples.
    """)

    dados = _carregar()
    hoje = hoje_iso()
    reg_hoje = next((d for d in dados if d.get("data") == hoje and d.get("tipo") == "gratidao"), None)

    with st.form("form_gratidao"):
        grat1 = st.text_input("1ª Gratidão", value=reg_hoje.get("grat1", "") if reg_hoje else "",
                               placeholder="Ex: Acordei com saúde", key="g1")
        grat2 = st.text_input("2ª Gratidão", value=reg_hoje.get("grat2", "") if reg_hoje else "",
                               placeholder="Ex: Tive um momento tranquilo", key="g2")
        grat3 = st.text_input("3ª Gratidão", value=reg_hoje.get("grat3", "") if reg_hoje else "",
                               placeholder="Ex: Vi meus filhos felizes", key="g3")
        intencao = st.text_input(
            "🌟 Minha intenção para hoje",
            value=reg_hoje.get("intencao", "") if reg_hoje else "",
            placeholder="Ex: Vou responder com mais calma",
            key="int"
        )
        protecao = st.text_area(
            "🛡️ Oração / Proteção simbólica (opcional)",
            value=reg_hoje.get("protecao", "") if reg_hoje else "",
            placeholder="Escreva uma intenção de proteção, oração ou afirmação...",
            max_chars=500,
            key="prot"
        )
        enviado = st.form_submit_button("💾 Salvar gratidão", use_container_width=True)

    if enviado:
        dados = [d for d in dados if not (d.get("data") == hoje and d.get("tipo") == "gratidao")]
        dados.append({
            "tipo": "gratidao",
            "data": hoje,
            "hora": datetime.now().strftime("%H:%M"),
            "grat1": grat1,
            "grat2": grat2,
            "grat3": grat3,
            "intencao": intencao,
            "protecao": protecao,
        })
        _salvar(dados)
        st.success("✅ Gratidão registrada!")
        st.balloons()
        st.rerun()

    if reg_hoje:
        st.markdown("---")
        st.markdown("**Sua gratidão de hoje:**")
        if reg_hoje.get("grat1"):
            st.markdown(f"🙏 {reg_hoje['grat1']}")
        if reg_hoje.get("grat2"):
            st.markdown(f"🙏 {reg_hoje['grat2']}")
        if reg_hoje.get("grat3"):
            st.markdown(f"🙏 {reg_hoje['grat3']}")
        if reg_hoje.get("intencao"):
            st.info(f"✨ Intenção: {reg_hoje['intencao']}")


def _meditacao():
    st.subheader("🧘 Meditação e Respiração")
    st.markdown(MEDITACAO_GUIADA)

    st.markdown("---")
    st.subheader("🌬️ Técnica de Respiração 4-4-6")
    st.markdown("""
    Use quando sentir estresse, irritação ou ansiedade:

    | Fase | Tempo | Instrução |
    |------|-------|-----------|
    | Inspirar | 4 segundos | Pelo nariz, lentamente |
    | Segurar | 4 segundos | Com calma |
    | Expirar | 6 segundos | Pela boca, solte tudo |

    Repita **5 vezes**. Você vai sentir a diferença.
    """)

    st.markdown("---")
    st.subheader("📝 Registrar meditação")

    arq = "data/meditacoes.json"
    meditacoes = carregar_json(arq, [])

    with st.form("form_med"):
        col1, col2 = st.columns(2)
        with col1:
            data_med = st.date_input("📅 Data", value=date.today())
            duracao = st.selectbox("⏱️ Duração", ["5 min", "10 min", "15 min", "20 min", "30 min+"])
        with col2:
            tipo_med = st.selectbox("🧘 Tipo", ["Respiração", "Meditação guiada", "Silêncio", "Oração", "Outro"])
            humor_depois = st.slider("😊 Humor após meditação", 0, 10, 7)

        obs_med = st.text_area("💭 Como foi?", placeholder="Descreva sua experiência...", max_chars=300)
        if st.form_submit_button("💾 Registrar", use_container_width=True):
            meditacoes.append({
                "data": data_med.isoformat(),
                "duracao": duracao,
                "tipo": tipo_med,
                "humor_depois": humor_depois,
                "observacoes": obs_med,
                "criado_em": datetime.now().isoformat(),
            })
            salvar_json(arq, meditacoes)
            st.success("✅ Meditação registrada!")
            st.rerun()


def _reflexao_simbolica():
    st.subheader("🔮 Reflexão Simbólica")
    st.markdown("""
    > *Use isso apenas como inspiração para reflexão. Não como previsão ou verdade absoluta.*
    """)

    hoje = date.today()
    num_dia = _calcular_numero_dia()
    reflexao_num = REFLEXOES_NUMEROLOGICAS.get(num_dia, "Dia especial. Siga seu instinto.")

    st.markdown(f"**Número do dia:** {num_dia}")
    st.info(f"🔢 *{reflexao_num}*")

    st.markdown("---")
    st.markdown("**Reflexões dos signos da família:**")

    for signo, info in SIGNOS_INFO.items():
        pessoa = {"Aquário": "Alexandre", "Touro": "Renata", "Gêmeos": "João Vitor", "Peixes": "Isabela"}.get(signo)
        with st.expander(f"♈ {signo} — {pessoa}"):
            st.markdown(f"**Elemento:** {info['elemento']}")
            st.markdown(f"**Qualidades:** {info['qualidade']}")
            st.warning(f"**Desafio simbólico:** {info['desafio']}")
            st.success(f"**Dica simbólica:** {info['dica']}")

    st.markdown("---")
    st.markdown("""
    ### 🌿 Ritual simbólico de limpeza da energia

    *Uma prática simbólica simples para renovar a energia da casa:*

    1. Abra uma janela por alguns minutos para renovar o ar.
    2. Acenda uma vela ou incenso (se quiser).
    3. Declare em voz alta ou mentalmente:
       > *"Peço que esta casa seja preenchida de paz, clareza e amor."*
    4. Respire fundo e solte o que foi pesado no dia.
    5. Agradeça por um momento bom do dia.

    *Ritual é símbolo. O que transforma é a intenção.*
    """)


def _historico():
    st.subheader("📜 Histórico de Gratidão")
    dados = _carregar()
    gratidoes = [d for d in dados if d.get("tipo") == "gratidao"]

    if not gratidoes:
        st.info("Nenhum registro de gratidão ainda.")
        return

    for reg in sorted(gratidoes, key=lambda x: x.get("data", ""), reverse=True)[:20]:
        data_fmt = formatar_data(reg["data"])
        with st.expander(f"🙏 {data_fmt}"):
            for chave in ["grat1", "grat2", "grat3"]:
                if reg.get(chave):
                    st.markdown(f"- {reg[chave]}")
            if reg.get("intencao"):
                st.info(f"✨ Intenção: {reg['intencao']}")
